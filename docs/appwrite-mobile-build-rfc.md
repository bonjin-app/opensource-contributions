# RFC: Appwrite Build — mobile builds, signing credentials, store submission, and OTA updates

## Summary

I would like to propose **Appwrite Build**, a mobile release workflow integrated into Appwrite projects.

The goal is to let teams build iOS and Android apps, manage signing credentials, submit builds to the App Store and Google Play, distribute preview builds, and publish OTA updates without moving their entire release process to a separate mobile CI/CD service.

For self-hosted Appwrite, a key part of the proposal is a **bring-your-own Mac runner** model for iOS builds. Appwrite would provide the queue, project integration, credential management, logs, artifacts, and release state, while the user connects their own Mac hardware for Xcode builds.

This is a proposal, not a claim about Appwrite's current roadmap. Implementation details, supported frameworks, pricing, and the boundary between open-source and Cloud features would need maintainer and community discussion.

---

## Alignment with Appwrite's vision

This proposal is not about expanding into an unrelated product area. It is about filling a gap in the direction Appwrite has publicly stated.

Appwrite describes its mission as:

> "Eliminate friction and abstract complexity for every creator." — [appwrite.io/company](https://appwrite.io/company)

Appwrite also positions itself as the "developers' cloud": one platform covering the full lifecycle — Imagine → Build → Deploy → Observe → Protect — removing tool-switching and integration burden. Being an open-source cloud that can be self-hosted, with an AI-agent-first approach (MCP), points in the same direction. Source: [The developers' cloud](https://appwrite.io/blog/post/the-developers-cloud)

Measured against that vision, the current state looks like this:

- **Deploy**: the web side is covered by Sites, but mobile Deploy — building, signing, store submission, and OTA updates — still lives in external tools such as EAS and fastlane. That gap is what this proposal aims to fill.
- **Protect**: managing iOS certificates and provisioning profiles, and Android keystores and upload keys, is a credential-protection problem that maps directly to the Protect stage.
- **Observe**: tracking store review status, rollout stages, and OTA distribution extends the Observe stage.
- **AI-agent-first**: for agents to run the full app lifecycle through APIs and MCP, the build, signing, submission, and OTA steps need to be exposed as APIs too. Today this is the one stage still tied to manual work and external tools.

In short, this proposal extends Appwrite's mission of eliminating friction and abstracting complexity to the mobile release stage, in a way consistent with an open-source, self-hostable cloud. This is the proposer's interpretation, not a claim about the Appwrite team's official roadmap or priorities.

---

## Problem

Appwrite already covers much of an application's backend and web deployment workflow through Auth, Databases/TablesDB, Storage, Functions, Sites, Messaging, Realtime, and Git-based deployments.

Mobile releases still require a separate set of tools and manual processes:

- Configuring iOS and Android build environments
- Managing Apple certificates, App IDs, capabilities, and provisioning profiles
- Managing Android keystores, upload keys, and Play App Signing state
- Uploading builds to App Store Connect and Google Play Console
- Tracking TestFlight, Play testing tracks, review status, and staged rollout
- Publishing JS bundle OTA updates with channels and rollback
- Sharing preview builds for pull requests and internal testing
- Managing build secrets, environment variables, caches, logs, and artifacts

Services such as Expo EAS, Codemagic, and Bitrise solve parts of this problem, but Appwrite users still need another account, another project configuration, another place to trust signing credentials, and another billing model.

This is especially noticeable for self-hosted users. They may already operate their own infrastructure and own Mac hardware, but Appwrite cannot currently coordinate mobile builds or the signing credential lifecycle for them.

---

## Proposal

Add a mobile build and release area to each Appwrite project.

### 1. Mobile build queue

- Build profiles per project and environment, such as development, preview, and production
- Platform selection: iOS and Android
- Branch, tag, or commit selection
- Build command and working directory configuration
- Environment variables and secret references
- Build states: queued, preparing, building, signing, uploading, succeeded, failed, and canceled
- Live log streaming
- Cancel and rerun actions
- Concurrency limits and queue priority
- Artifact storage for `.ipa`, `.aab`, and `.apk` files
- Storage for dSYM files, ProGuard/R8 mapping files, checksums, and build metadata
- Artifact retention and cleanup policies

### 2. Android builds

- Linux runners for Gradle-based builds
- `.aab` and `.apk` generation
- Build variant and flavor selection
- JDK, Android SDK, and NDK version management
- Gradle and dependency caching
- Clear separation between unsigned and signed artifacts

Android has fewer infrastructure constraints than iOS and could be part of an MVP.

### 3. iOS builds with connected Mac runners

iOS builds require macOS, Xcode, and Apple hardware constraints that cannot be solved with ordinary Linux containers.

Proposed model:

1. Appwrite Cloud may optionally provide a managed Mac build pool.
2. Self-hosted users register their own Mac mini, Mac Studio, MacBook, or other Mac as a runner.
3. A runner agent connects outbound to Appwrite and receives build jobs.
4. Source code is checked out into an isolated job directory.
5. Signing credentials are injected only for the build and removed afterward.
6. Logs and artifacts are uploaded back to Appwrite.

Runner management should include:

- macOS and Xcode version reporting
- Online status and heartbeat
- Concurrency limits
- Project or team-level runner access control
- Runner token rotation and revocation
- Per-job temporary directories and cache isolation

Managed Mac capacity and pricing would require separate evaluation. The self-hosted runner model is a potential differentiator, but runner isolation and update policy need careful design.

### 4. iOS certificate and provisioning profile management

With a user-connected App Store Connect API key, Appwrite could automate:

- Bundle ID/App ID lookup and registration
- Capability checks and activation, such as Push Notifications, Sign in with Apple, App Groups, Associated Domains, and iCloud
- Development and distribution certificate creation
- CSR generation and certificate installation on the runner
- Provisioning profile creation and regeneration
- Development, Ad Hoc, TestFlight, and App Store profile separation
- Registered device UDID lookup and addition
- Certificate and profile expiration reporting
- Expiration notifications and renewal workflows
- Detection of revoked certificates and invalid profiles

Principles:

- The Apple Developer account remains owned by the user or organization.
- Appwrite only calls Apple APIs within the permissions explicitly connected by the user.
- Private keys are never exposed in plain text through the UI or logs.
- Certificate creation, export, and revocation require strong permissions and audit logs.
- The UI should clearly state where Apple policy limits automation.

### 5. Android keystore and upload key management

- Upload an existing keystore
- Generate a new upload key
- Display key alias, certificate fingerprint, algorithm, and expiration information
- Encrypt keystore and key passwords at rest
- Decrypt only temporarily during signing
- Record whether Play App Signing is enabled
- Distinguish the app signing key from the upload key
- Provide upload-key reset guidance
- Restrict key export to highly privileged users and audit every export

Appwrite should not overpromise recovery. Losing certain Android signing keys can have permanent consequences depending on the Play App Signing setup.

### 6. Store submission and review tracking

#### App Store Connect

- Upload builds
- Distribute to TestFlight groups
- Attach a build to an app version
- Pre-submission checklist
- Review status tracking
- Held release and phased release status
- Links to rejection details and Resolution Center messages

#### Google Play Console

- Upload `.aab` files
- Select internal, closed, open testing, or production tracks
- Configure staged rollout percentages
- Track review and release status
- Manage release notes

Production submission should require explicit confirmation and environment-specific permissions. Optional approval workflows should be considered to prevent accidental releases.

### 7. OTA updates

For React Native/Expo-style applications, Appwrite could provide JS bundle and asset updates with:

- Update channels such as production, staging, and preview
- Runtime version and native build compatibility checks
- Platform-specific bundles
- Staged rollout, for example 1% → 10% → 50% → 100%
- Immediate rollback
- Targeting by build, channel, or user group
- Update signing and integrity verification
- Download and successful-apply metrics

OTA updates must not replace native code, native modules, permissions, or other changes that require a new store build. Incompatible runtime versions should not receive updates.

### 8. Preview builds and QR-based internal distribution

- Automatically build pull requests or selected branches
- Provide the latest preview build link per branch
- Generate QR codes that open an install page on a device
- Distinguish iOS Ad Hoc/TestFlight flows from Android internal testing/APK flows
- Expiring links and access control
- Build status comments with commit and artifact links
- Automatic cleanup of old preview artifacts

QR codes do not remove iOS distribution constraints. The UI should clearly explain UDID registration and TestFlight requirements where they apply.

### 9. Secrets, environment variables, and cache

- Variables scoped by project, environment, and build profile
- Separation between plain variables and secrets
- Secret masking in logs
- Injection only into authorized build jobs
- Separation between permission to use a secret and permission to view it
- Change history and last-used timestamps
- Dependency, Gradle, and CocoaPods caching
- Cache keys based on lockfiles and relevant configuration
- Project-level cache isolation, size limits, and expiration
- Option to run a production build without cache

---

## Relationship to existing Appwrite features

This proposal should reuse existing Appwrite concepts instead of creating a separate product silo.

| Existing feature | Current role | Relationship to this proposal |
|---|---|---|
| Functions | Serverless function deployment and execution | Mobile binary builds and store submission are separate concerns |
| Sites | Web application builds and hosting | Does not cover iOS/Android packaging, signing, or store release |
| Storage | File storage | Could store artifacts, OTA bundles, dSYM files, and mapping files |
| Auth | User authentication | Could support team roles, build permissions, and audit identity |
| Messaging | Push, email, and SMS delivery | APNs/FCM credentials should remain distinct from build signing credentials |
| Git integration | Repository connection and deployment triggers | Could trigger mobile builds and pull request previews |
| Realtime | Live updates | Could stream build state and logs |
| Monitors/Reviews | Operations and development assistance | Could notify users about runner health, expiring credentials, and review changes |

Credential encryption, runner isolation, and mobile signing still require dedicated design. They cannot be solved only by reusing existing features.

---

## iOS constraints

| Constraint | Impact | Proposed handling |
|---|---|---|
| Mac hardware and macOS are required for Xcode builds | Linux containers cannot build iOS apps | Managed Mac pool and/or bring-your-own Mac runner |
| Apple Developer account is required | Certificates, TestFlight, and App Store distribution depend on the user's account | User-owned account connection; Appwrite does not own the account |
| Certificates and profiles are complex | Capability changes may require profile regeneration | App Store Connect API synchronization |
| Ad Hoc distribution requires registered devices | Internal iOS distribution is limited by UDID registration | UDID management UI and TestFlight guidance |
| OTA updates are limited | Native changes still require a store build | Runtime compatibility checks and clear warnings |
| Enterprise certificates are restricted | Misuse can lead to account sanctions | Do not offer by default, or require explicit policy acknowledgement |
| App Review is not guaranteed | Metadata, privacy, and functionality can cause rejection | Submission checklist and status tracking without approval promises |
| APNs credentials are separate | Push credentials differ from build signing credentials | Keep Messaging credentials and build credentials separate |

---

## Security considerations

Signing credentials control application identity and update authority, so they need stronger protection than ordinary environment variables.

### Storage

- Encrypt private keys, keystores, and store API keys with envelope encryption.
- Use per-project data encryption keys.
- Protect master keys with KMS in Cloud and a clearly documented key-management model for self-hosted deployments.
- Store only ciphertext and metadata in the database.
- Keep credentials encrypted in backups.

### Use during builds

- Deliver credentials only to approved build jobs.
- Use TLS and short-lived, job-scoped tokens.
- Remove credential files from the runner after the job.
- Mask secrets in logs and error messages.
- Disable raw credential download by default.

### Permission separation

Suggested roles:

- Viewer: view builds and release status
- Developer: run preview builds
- Release Manager: submit to stores and manage OTA rollout
- Credential Admin: manage certificates, keystores, and store API keys
- Owner: grant permissions and approve credential export

Optional two-person approval could be considered for production submission and credential export.

### Audit logs

Record events such as:

- Credential registration, replacement, revocation, and export
- Certificate creation and provisioning profile generation
- Build executor and credential IDs used
- Store submission and rollout percentage changes
- OTA publication, pause, and rollback
- Runner registration, token rotation, and disconnection

Audit logs must never contain secret values.

### Expiration management

- Show expiration dates for certificates, profiles, API keys, and keystores
- Notify users before expiration, for example 60, 30, and 7 days in advance
- Distinguish automatically renewable items from manual actions
- Block production builds with expired credentials

Full automatic renewal should not be promised where Apple or Google policy and account permissions limit automation.

---

## Suggested roadmap

### Phase 0: Research and validation

- Survey Appwrite users about mobile frameworks and release workflows
- Decide whether Expo/React Native, Flutter, or native projects come first
- Validate the Mac runner security model
- Confirm App Store Connect API and Google Play API permission scopes
- Evaluate reuse of existing open-source tooling such as fastlane

### Phase 1: MVP

- Android build queue
- Bring-your-own Mac runner for iOS builds
- Build logs and artifact storage
- Environment variables and secrets
- Basic caching
- Manual certificate/keystore registration
- Preview build links and QR codes

The MVP should validate safe build execution and credential injection before automating store submission.

### Phase 2: Credential automation

- App Store Connect API connection
- App ID, certificate, and provisioning profile automation
- Android keystore generation and Play App Signing status
- Expiration notifications
- Stronger role-based permissions and audit logs

### Phase 3: Submission and testing distribution

- TestFlight upload and group distribution
- Google Play testing track upload
- App Store and Google Play review tracking
- Production submission approval flow
- Staged rollout management

### Phase 4: OTA and advanced distribution

- OTA channels
- Runtime compatibility checks
- Staged rollout and rollback
- Update metrics
- More advanced pull request previews
- Evaluation of a managed Mac build pool

Each phase should be independently useful. Security review should gate expansion into credential automation and production submission.

---

## Alternatives

| Alternative | Strengths | Limitations | Potential Appwrite differentiation |
|---|---|---|---|
| Expo EAS | Deep Expo integration, credential management, OTA updates, submission workflow | Expo-centered, separate SaaS and billing, limited self-hosted runner model | Appwrite project integration and self-hosted Mac runners |
| Codemagic | Broad mobile framework support and managed Mac environments | Separate service and credential trust boundary | Backend, storage, permissions, and releases in one project |
| Bitrise | Mobile CI/CD specialization and workflows | Separate platform, learning curve, and cost | Reuse of Appwrite project and team model |
| fastlane | Open source, flexible automation, self-hosted execution | Setup and maintenance burden; queue and UI must be built separately | Appwrite could provide UI, queue, permissions, and credential lifecycle while using fastlane internally |
| GitHub Actions | General-purpose CI and large ecosystem | Mac runner cost/capacity and manual mobile credential setup | Mobile-release-specific workflow and credential lifecycle management |

Appwrite does not need to implement every CI feature from scratch. Using proven tools inside runners while Appwrite provides project management, queueing, permissions, credential protection, and release tracking is worth evaluating.

---

## Open questions

1. Which mobile stack should be supported first: Expo/React Native, Flutter, or native iOS/Android?
2. Can a managed Mac build pool be offered at a sustainable Cloud price?
3. How should self-hosted runners isolate untrusted build scripts from the host?
4. How should self-hosted encryption keys be backed up and recovered?
5. Should the OTA protocol be custom or compatible with an existing update protocol?
6. How narrowly can App Store Connect API key permissions be scoped?
7. How should Google Play service account permissions be separated by project?
8. What artifact and log retention limits are appropriate?
9. How quickly can automation adapt to Apple and Google policy changes?
10. Where should the boundary be between open-source core features and Cloud-only features?

---

## Success criteria

A first version would be successful if:

- A user can complete a mobile build from an Appwrite project without configuring a separate mobile CI service.
- iOS certificate expiration problems are prevented through advance notifications.
- Android upload key and Play App Signing status are visible in one place.
- A pull request preview build can be installed through a QR code where platform rules allow it.
- Store submission and review status are visible in Appwrite.
- OTA updates can be rolled out gradually and rolled back safely.
- Every credential use is recorded in an audit log.

Specific numeric targets should be defined after user research and beta usage.

---

## Closing

Adding mobile builds, signing credentials, store submission, and OTA updates would expand Appwrite from a backend platform toward a complete application release platform.

The bring-your-own Mac runner model is particularly interesting for self-hosted users because it addresses the iOS hardware constraint while preserving Appwrite's self-hosted identity.

Because signing credentials have a large security impact, encryption, permission separation, audit logs, and expiration management should be designed before expanding the feature surface. A phased approach starting with Android builds and Mac-runner-based iOS builds, followed by credential automation, store submission, and OTA updates, seems like a practical path.

Feedback on scope, supported frameworks, runner security, and the open-source/Cloud boundary would be appreciated.

> Disclosure: This proposal was prepared with AI assistance and reviewed as a draft for discussion. It does not claim that the proposed features currently exist or that they are part of Appwrite's official roadmap.
