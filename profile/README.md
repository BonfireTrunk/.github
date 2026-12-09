<p align="center">
  <img src="https://avatars.githubusercontent.com/u/36985959?s=240&v=4" alt="Bonfire Trunk" width="120">
</p>

<h1 align="center">Bonfire Trunk</h1>

<p align="center">
  <b>We build software products, and open source the parts worth sharing.</b>
</p>

<p align="center">
  <a href="https://central.sonatype.com/namespace/today.bonfire.oss"><img alt="Maven Central: today.bonfire.oss" src="https://img.shields.io/badge/maven%20central-today.bonfire.oss-e8590c?style=flat-square"></a>
  <img alt="Java 21+" src="https://img.shields.io/badge/java-21%2B-e8590c?style=flat-square">
</p>

---

### Open source

Each project grew out of something our own software needed.

#### Java libraries

Small, focused libraries for Java 21 and later, published to Maven Central under `today.bonfire.oss`.

| Library | What it does | Latest | License |
| :-- | :-- | :-- | :-- |
| [**simple-object-pool**](https://github.com/BonfireTrunk/simple-object-pool) | Thread-safe, configurable object pooling with idle eviction and abandoned-object cleanup. No dependencies beyond SLF4J. | [![simple-object-pool on Maven Central](https://img.shields.io/maven-central/v/today.bonfire.oss/simple-object-pool?style=flat-square&color=e8590c&label=)](https://central.sonatype.com/artifact/today.bonfire.oss/simple-object-pool) | Apache-2.0 |
| [**bth4j**](https://github.com/BonfireTrunk/bth4j) | Background tasks with at-least-once delivery: immediate, scheduled, recurring and queued tasks, stored in Redis or Valkey, PostgreSQL or SQLite. | [![bth4j-core on Maven Central](https://img.shields.io/maven-central/v/today.bonfire.oss/bth4j-core?style=flat-square&color=e8590c&label=)](https://central.sonatype.com/artifact/today.bonfire.oss/bth4j-core) | MPL-2.0 |
| [**jutils**](https://github.com/BonfireTrunk/jutils) | Everyday helpers: hashing and encoding, random values, validation, country codes, context-aware parallel tasks and small web utilities. | [![jutils on Maven Central](https://img.shields.io/maven-central/v/today.bonfire.oss/jutils?style=flat-square&color=e8590c&label=)](https://central.sonatype.com/artifact/today.bonfire.oss/jutils) | Apache-2.0 |
| [**jedis**](https://github.com/BonfireTrunk/jedis) | A fork of the [Jedis](https://github.com/redis/jedis) Redis client for Java 21 and later, with its connection pool built on simple-object-pool. | [![jedis on Maven Central](https://img.shields.io/maven-central/v/today.bonfire.oss/jedis?style=flat-square&color=e8590c&label=)](https://central.sonatype.com/artifact/today.bonfire.oss/jedis) | MIT |
| [**oss-parent**](https://github.com/BonfireTrunk/oss-parent) | The shared Maven parent POM behind these libraries: managed versions, a Java 21 baseline and release profiles. | [![bonfire-oss-parent on Maven Central](https://img.shields.io/maven-central/v/today.bonfire.oss/bonfire-oss-parent?style=flat-square&color=e8590c&label=)](https://central.sonatype.com/artifact/today.bonfire.oss/bonfire-oss-parent) | Apache-2.0 |

#### Go

Tools and libraries written in Go.

| Project | What it does | License |
| :-- | :-- | :-- |
| [**lorvik**](https://github.com/BonfireTrunk/lorvik) | A task tracker that humans and AI agents share: agents pull, claim and finish work on a board, and humans answer their questions. Pre-release. | AGPL-3.0 server, Apache-2.0 CLI |
| [**torrap**](https://github.com/BonfireTrunk/torrap) | A tiny HTTP request-echo server: send it any request and it repeats it back as JSON, while a live web UI shows everything it captured. | AGPL-3.0 |
| [**bth4go**](https://github.com/BonfireTrunk/bth4go) | A Go port of bth4j: background tasks with at-least-once delivery. Planned; nothing is usable yet. | Not chosen yet |

### Beyond open source

Open source is one part of what we do. Bonfire Trunk also designs, builds and runs its own software products, and the projects above are the general-purpose pieces that came out of that work.

### Get involved

- **Contribute:** start with the [contributing guide](https://github.com/BonfireTrunk/.github/blob/prime/CONTRIBUTING.md). Every pull request includes accepting the [Contributor Agreement](https://github.com/BonfireTrunk/.github/blob/cla-v1/CLA.md) with a checkbox.
- **Report a vulnerability:** privately, as described in the [security policy](https://github.com/BonfireTrunk/.github/blob/prime/SECURITY.md). Please don't open a public issue.
- **Be kind:** everyone taking part follows the [code of conduct](https://github.com/BonfireTrunk/.github/blob/prime/CODE_OF_CONDUCT.md).
- **Say hello:** [oss@bonfire.today](mailto:oss@bonfire.today)
