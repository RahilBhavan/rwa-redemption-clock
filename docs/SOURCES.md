# Sources

All sources below were accessed 2026-11-26 UTC. Publication or explorer verification dates appear where available. Issuer guides can change. The hashes identify the Markdown bytes reviewed on that date, and the excerpts record the specific mechanics relied on.

## Issuers and route operators

| Source and date | Role and observation |
| --- | --- |
| [Ondo Ethereum contract addresses](https://docs.ondo.finance/addresses.md) · undated | Primary issuer registry. Identifies Ethereum OUSG and the active InstantManager as the contracts for instant purchases and redemptions. The separate legacy manager is listed as deprecated on 2025-04-07. |
| [Ondo OUSG redeeming](https://docs.ondo.finance/qualified-access-products/ousg/redeeming.md) · undated | Primary issuer documentation. The instant route “takes place as an atomic transaction.” It gives separate expected timing for non-instant redemption. |
| [Ondo OUSG instant limits](https://docs.ondo.finance/qualified-access-products/ousg/instant-limits.md) · undated | Primary issuer documentation. Global and per-investor limits apply, and USDC availability can constrain the instant route. |
| [Ondo's description of BUIDL and OUSG liquidity](https://ondo.finance/blog/building-on-buidl-how-ondo-leverages-blackrocks-tokenized-treasuries) · 2024-08-28 | Primary for Ondo's own route and its use of third-party liquidity. Distinguishes the BUIDL fund fulfilling a redemption from Circle buying BUIDL shares. |
| [Superstate smart contracts](https://docs.superstate.com/investors/smart-contracts.md) · undated | Primary transfer-agent documentation. Identifies Ethereum USTB and RedemptionIdle, with “burn USTB from the investor’s wallet and receive USDC in one transaction” under RedemptionIdle. Also describes the explicit recipient and insufficient-liquidity behavior. |
| [Superstate redeeming guide](https://docs.superstate.com/investors/tokenized-funds/redeem.md) · undated | Primary transfer-agent documentation. Portal-selected destinations can include USD in a bank account or USDC sent to a supported network. Standalone `offchainRedeem` initiates the regular route. |
| [Superstate introducing Protocol Mint and Redeem for USTB](https://superstate.com/newsroom/introducing-protocol-mint-and-redeem-for-ustb) · 2024-12-10 | Primary announcement date. Use the smart contracts documentation for the mechanism. |
| [Superstate USTB asset page and risk factors](https://superstate.com/assets/ustb) · undated | Primary product and public risk summary. Describes the Protocol Redeem limits, liquidity availability and affiliated advances. The page refers readers to the separate offering memorandum. Its summary is the source here. |
| [Circle USDC token addresses](https://developers.circle.com/stablecoins/usdc-contract-addresses) · undated | Primary stablecoin issuer registry. Identifies the Ethereum USDC contract. |
| [Circle BUIDL transfer announcement](https://www.circle.com/pressroom/circle-announces-usdc-smart-contract-for-transfers-by-blackrocks-buidl-fund-investors) · 2024-04-11 | Primary source for Circle's route. Circle describes transfers of BUIDL to Circle for USDC “on the secondary market.” This source supports the liquidity exchange classification. |

| Markdown bytes reviewed | SHA-256 |
| --- | --- |
| Ondo addresses | `ebe5453832610c12939c93e5b642173ca2de732585997a9d2474f649e234a1bc` |
| Ondo redeeming | `b7c515ed38ab89bc3a51e14fb8fe4b52ef8bad6f1f9b11c192879e15d8547cdb` |
| Superstate smart contracts | `52477aa909087508a0b45fe4e0f38b460221001596803495c98de4d963873d4d` |
| Superstate redeeming guide | `b4b54c1119c24dc06ed617569f8240041e2ab064b100459f3d156681b5273212` |

## Code and chain

| Source | Role and observation |
| --- | --- |
| [OUSG manager source and deployed runtime](https://eth.blockscout.com/api/v2/smart-contracts/0x93358db73b6cd4b98d89c8f5f230e81a95c2643a) · explorer verification 2025-04-14 | Contract source supplied via a third-party explorer. `OUSG_InstantManager.redeem` calls `transferFrom` then `burn`. The included `BaseRWAManager._processRedemption` pulls liquidity, transfers to `_msgSender()` and emits `Redemption`. `IBaseRWAManagerEvents` provides the ABI fields. |
| [USTB RedemptionIdle implementation source and runtime](https://eth.blockscout.com/api/v2/smart-contracts/0x8efba8af37af48d2e0a04b0aae60f0e9bc8de007) · explorer verification 2025-04-29 | Contract source supplied via a third-party explorer. Both `redeem` overloads enter `_redeem`. Its operation sequence is `transferFrom`, USDC payout, token `offchainRedeem`, then `RedeemV2`. |
| [USTB token implementation source and runtime](https://eth.blockscout.com/api/v2/smart-contracts/0xb3ac55dd09aa70e9bfbb12f45cd38a1f1597588c) · explorer verification 2026-07-21 | Contract source supplied via a third-party explorer. `offchainRedeem` checks the caller, burns tokens held by that caller and emits `OffchainRedeem`. The historical proxy slot points to this implementation at both positive USTB blocks. |
| [OUSG manager transaction list](https://eth.blockscout.com/api/v2/addresses/0x93358db73b6cd4b98d89c8f5f230e81a95c2643a/transactions), [RedemptionIdle transaction list](https://eth.blockscout.com/api/v2/addresses/0x4c21b7577c8fe8b0b0669165ee7c8f67fa1454cf/transactions), [USTB token transaction list](https://eth.blockscout.com/api/v2/addresses/0x43415eb6ff9db7e26a15b704e7a3edce97d31c4e/transactions) | Secondary discovery indexes. Live lists move. Individual receipt and block IDs are fixed in [Results](RESULTS.md) and the [receipt fixture](../evidence/kill-test.json). |
| [PublicNode Ethereum RPC](https://ethereum-rpc.publicnode.com), [dRPC Ethereum RPC](https://eth.drpc.org) | Public delivery of primary Ethereum ledger and state data. PublicNode supplies transaction, receipt and block. dRPC supplies block-hash cross-checks, historical code, implementation slots, token decimals and bounded event lookups. [Reproduction commands](METHOD.md#reproduce). |

The runtime and source pins are in [the fixture](../evidence/kill-test.json). A runtime byte comparison corroborates Blockscout's reported deployment association. Source verification status is the explorer's reported partial match.

## Individual source checks

Run from the repository root. The live case commands in [Method](METHOD.md#reproduce) check the individual receipts and historical code pins. The following reads expose the issuer claims and the source statements to inspect independently.

```sh
curl -fsSL https://docs.ondo.finance/addresses.md | rg -i '93358db73|1b19c193'
curl -fsSL https://docs.ondo.finance/qualified-access-products/ousg/redeeming.md | rg 'atomic transaction|non-instant redemptions'
curl -fsSL https://docs.ondo.finance/qualified-access-products/ousg/instant-limits.md | rg 'Individual Limit|Global Limit|availability of USDC'
curl -fsSL https://docs.superstate.com/investors/smart-contracts.md | rg -i '43415eb6|4c21b757|receive usdc in one transaction|redeem function variant'
curl -fsSL https://docs.superstate.com/investors/tokenized-funds/redeem.md | rg 'offchainRedeem|Payout Destination'
curl -fsSL https://superstate.com/assets/ustb | rg -oi 'liquidity facility with an affiliated provider|dynamic daily limits'
curl -fsSL https://superstate.com/newsroom/introducing-protocol-mint-and-redeem-for-ustb | rg -o 'Dec 10, 2024' | head -1
curl -fsSL https://developers.circle.com/stablecoins/usdc-contract-addresses | rg -io '0xa0b86991c6218b36c1d19d4a2e9eb0ce3606eb48' | head -1
curl -fsSL https://www.circle.com/pressroom/circle-announces-usdc-smart-contract-for-transfers-by-blackrocks-buidl-fund-investors | rg -oi 'on the secondary market' | head -1
curl -fsSL https://ondo.finance/blog/building-on-buidl-how-ondo-leverages-blackrocks-tokenized-treasuries | rg -oi 'circle agreed to initially allocate' | head -1
```

```sh
contracts=https://eth.blockscout.com/api/v2/smart-contracts
curl -fsSL "$contracts/0x93358db73b6cd4b98d89c8f5f230e81a95c2643a" |
  jq -r '.source_code, (.additional_sources[] | select(.file_path | endswith("/BaseRWAManager.sol")) | .source_code)' |
  rg -n 'function redeem\(|rwaToken\).(transferFrom|burn)|withdrawToken|safeTransfer\(_msgSender|emit Redemption'
curl -fsSL "$contracts/0x8efba8af37af48d2e0a04b0aae60f0e9bc8de007" |
  jq -r '.source_code' |
  rg -n 'function _redeem|SUPERSTATE_TOKEN.safeTransferFrom|USDC.safeTransfer\(|\.offchainRedeem\(|emit RedeemV2'
curl -fsSL "$contracts/0xb3ac55dd09aa70e9bfbb12f45cd38a1f1597588c" |
  jq -r '.source_code' |
  rg -n -A6 'function offchainRedeem\(uint256 amount\) external virtual'
```

## Logger RPC and independent checks

Accessed 2026-11-26 UTC.

| Source | Role and observation |
| --- | --- |
| [Ethereum JSON-RPC API](https://ethereum.org/developers/docs/apis/json-rpc/) | Primary technical reference for `finalized`, block/receipt lookups and positional `eth_getLogs` topics. |
| [dRPC Ethereum RPC](https://eth.drpc.org), [BlockPI Ethereum RPC](https://ethereum.public.blockpi.network/v1/rpc/public) | Public delivery of primary ledger data. Both supplied finalized headers, historical block pins, and the matching mint/burn log sets. dRPC supplied the full transaction and receipt used for classification. dRPC rejected trial ranges of 512 blocks and larger, and accepted the 100-block production chunks. |
| [Flashbots Ethereum Protect RPC](https://rpc.flashbots.net), [PublicNode Ethereum RPC](https://ethereum-rpc.publicnode.com) | Public delivery of primary ledger data for spot checks. Flashbots served separate 50-block all-`Transfer` reads by fund. PublicNode served individual receipts for the two burns from those reads. PublicNode returned HTTP 403 for historical range logs. The checks below use read methods only. |

Run from the repository root. This spot check scans the first 50 pinned blocks per token using only the `Transfer` signature in the RPC filter. It filters zero addresses locally and checks the selected raw receipt logs against the pinned payload without invoking the logger or payout classifier.

```sh
python - <<'PY'
import json
from pathlib import Path
from scripts.kill_test import OUSG, USTB, PUBLICNODE, TRANSFER, ZERO, indexed, rpc

pin = json.loads(Path("evidence/logger-backfill.json").read_text())
first, last = 26477920, 26477969
expected = {}
for chunk in pin["chunks"]:
    for transaction in chunk["transactions"]:
        receipt = transaction["receipt"]
        if first <= receipt["block"] <= last:
            for event in transaction["events"]:
                key = (receipt["block"], event["log_index"], receipt["hash"])
                expected[key] = (receipt, event)

observed = set()
for token in (OUSG, USTB):
    logs = rpc("https://rpc.flashbots.net", "eth_getLogs", {
        "address": token, "fromBlock": hex(first), "toBlock": hex(last),
        "topics": [TRANSFER],
    })
    for log in logs:
        if indexed(ZERO) not in log["topics"][1:3]:
            continue
        key = (int(log["blockNumber"], 16), int(log["logIndex"], 16), log["transactionHash"])
        assert key not in observed, key
        observed.add(key)
        receipt, event = expected[key]
        raw = rpc(PUBLICNODE, "eth_getTransactionReceipt", receipt["hash"])
        assert raw["blockHash"] == log["blockHash"] == receipt["block_hash"]
        assert raw["status"] == "0x1"
        indices = {event["log_index"], event["payout"]["payout_log"]}
        pinned = [(entry["index"], entry["address"], entry["topics"], entry["data"])
                  for entry in receipt["logs"] if entry["index"] in indices]
        live = [(int(entry["logIndex"], 16), entry["address"], entry["topics"], entry["data"])
                for entry in raw["logs"] if int(entry["logIndex"], 16) in indices]
        assert live == pinned
        print(event["fund"], key[0], key[2], [entry[0] for entry in live])
assert observed == set(expected)
PY
```
