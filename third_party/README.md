# Flexisip source integration

This checkout includes the upstream Flexisip proxy and conference server as
separate Git submodules. The pins match the versions staged for Laura on
herndon-lab.

| Path | Upstream release |
| --- | --- |
| `third_party/flexisip` | Flexisip 2.6.1 |
| `third_party/flexisip-conference` | Flexisip Conference 1.0.2 |

Fetch the two source trees and their upstream dependencies from the root of the
RustPBX checkout.

```sh
git submodule update --init --recursive -- third_party/flexisip third_party/flexisip-conference
```

Build and run the Flexisip components as separate services using their upstream
build instructions. The submodules retain their upstream license and copyright
files. The RustPBX workspace does not compile or link either submodule.

These source pins provide the upstream components for the chat integration.
To enable Laura on extension 1002, the deployment still needs configured SIP
MESSAGE routing and a bot that sends replies and participates in Linphone rooms
under that identity. The source checkout alone does not activate those routes.
