import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { setTimeout as sleep } from 'node:timers/promises';
import { Client, TablesDB, Realtime } from 'appwrite';
import { Client as ServerClient, TablesDB as ServerTablesDB } from 'node-appwrite';

// Published SDKs, not copied implementations. No Appwrite account or network
// endpoint is contacted by the tests. Realtime uses an in-memory socket.
const version = (name) => JSON.parse(readFileSync(new URL(
    'node_modules/' + name + '/package.json', import.meta.url), 'utf8')).version;

test('#177: published Web and Node SDK expose different bulk APIs', () => {
    assert.equal(version('appwrite'), '30.1.0');
    assert.equal(version('node-appwrite'), '33.0.0');
    const web = new TablesDB(new Client());
    const server = new ServerTablesDB(new ServerClient());
    for (const sdk of [web, server]) {
        assert.equal(typeof sdk.upsertRow, 'function');
    }
    assert.equal(typeof web.upsertRows, 'undefined');
    assert.equal(typeof server.upsertRows, 'function');
    for (const method of ['createRows', 'updateRows', 'deleteRows']) {
        assert.equal(typeof web[method], 'undefined', method);
        assert.equal(typeof server[method], 'function', method);
    }
});

class MockSocket extends EventTarget {
    static CONNECTING = 0;
    static OPEN = 1;
    static CLOSING = 2;
    static CLOSED = 3;
    static instances = [];
    readyState = MockSocket.CONNECTING;
    sent = [];
    constructor(url) {
        super();
        this.url = url;
        assert.match(url, /^wss:\/\/example\.invalid\//);
        MockSocket.instances.push(this);
        queueMicrotask(() => {
            if (this.readyState !== MockSocket.CONNECTING) return;
            this.readyState = MockSocket.OPEN;
            this.dispatchEvent(new Event('open'));
        });
    }
    send(raw) {
        assert.equal(this.readyState, MockSocket.OPEN);
        this.sent.push(JSON.parse(raw));
    }
    receive(frame) {
        assert.equal(this.readyState, MockSocket.OPEN);
        this.dispatchEvent(new MessageEvent('message', { data: JSON.stringify(frame) }));
    }
    close(code = 1000) {
        if (this.readyState === MockSocket.CLOSED) return;
        this.readyState = MockSocket.CLOSED;
        this.dispatchEvent(Object.assign(new Event('close'), { code }));
    }
    subscribeFrames() {
        return this.sent.filter(frame => frame.type === 'subscribe');
    }
    connect() {
        this.receive({ type: 'connected', data: { channels: [], user: {} } });
    }
    acknowledge() {
        const frame = this.subscribeFrames().at(-1);
        assert.ok(frame, 'subscribe frame required');
        this.receive({ type: 'response', data: {
            to: 'subscribe', success: true, subscriptions: frame.data
        } });
        return frame.data[0].subscriptionId;
    }
    rowEvent(subscriptionId, id) {
        this.receive({ type: 'event', data: {
            channels: ['tablesdb.demo.tables.rows.rows'],
            events: ['tablesdb.demo.tables.rows.rows.' + id + '.create'],
            timestamp: '2026-12-14T00:00:00.000Z',
            payload: { $id: id },
            subscriptions: [subscriptionId]
        } });
    }
}

async function waitFor(predicate, ms = 5000) {
    const deadline = Date.now() + ms;
    while (!predicate()) {
        if (Date.now() >= deadline) throw new Error('Timed out waiting for mock socket');
        await sleep(10);
    }
}

test('#197: transport open and subscribe resolution precede registration; reconnect repeats the boundary', { timeout: 12000 }, async () => {
    const originalSocket = Object.getOwnPropertyDescriptor(globalThis, 'WebSocket');
    const originalWindow = Object.getOwnPropertyDescriptor(globalThis, 'window');
    const replace = (name, value) => Object.defineProperty(globalThis, name, {
        configurable: true, writable: true, value
    });
    const restore = (name, descriptor) => descriptor
        ? Object.defineProperty(globalThis, name, descriptor)
        : delete globalThis[name];
    MockSocket.instances = [];
    replace('WebSocket', MockSocket);
    replace('window', { setInterval, clearInterval, setTimeout, clearTimeout,
        localStorage: { getItem: () => null, setItem: () => {} } });
    const rt = new Realtime(new Client().setEndpoint('https://example.invalid/v1').setProject('repro'));
    let opens = 0;
    const events = [];
    rt.onOpen(() => opens++);
    try {
        const handle = await rt.subscribe('tablesdb.demo.tables.rows.rows', event => events.push(event.payload.$id));
        assert.equal(opens, 1);
        const first = MockSocket.instances[0];
        assert.equal(first.subscribeFrames().length, 0, 'application handshake not received');
        assert.equal(typeof handle.unsubscribe, 'function');

        // A consumer may read an initial snapshot here even though the server
        // has not registered the subscription. A controlled server fixture
        // can choose to commit its only change before registering.
        first.connect();
        assert.equal(first.subscribeFrames().length, 1);
        assert.equal(events.length, 0);
        const firstId = first.acknowledge();
        assert.ok(firstId);
        assert.deepEqual(events, [], 'ack is not a row event');
        first.rowEvent(firstId, 'after-registration');
        assert.deepEqual(events, ['after-registration']);

        first.close(4000);
        await waitFor(() => MockSocket.instances.length === 2 && opens === 2);
        const second = MockSocket.instances[1];
        assert.equal(second.subscribeFrames().length, 0, 'reconnect open is not registration');
        second.connect();
        assert.equal(second.subscribeFrames().length, 1);
        const secondId = second.acknowledge();
        assert.equal(secondId, firstId, 'SDK re-registers the same subscription');
        second.rowEvent(secondId, 'after-reconnect');
        assert.deepEqual(events, ['after-registration', 'after-reconnect']);
        await handle.unsubscribe();
        second.rowEvent(secondId, 'after-unsubscribe');
        assert.deepEqual(events, ['after-registration', 'after-reconnect']);
    } finally {
        try { await rt.disconnect(); }
        finally {
            restore('WebSocket', originalSocket);
            restore('window', originalWindow);
        }
    }
});
