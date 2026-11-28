# Sources

Unless otherwise marked, sources were accessed 2026-11-26 UTC. Publication or explorer verification dates appear where available. The repository stores public ledger inputs and derived rows, with SHA-256 pins for publisher responses. Fetch issuer documents from their publishers under the applicable third-party terms. HTML hashes can change with page generation, localization or maintenance. Read the relevant passage again if a hash changes.

## Issuer source fingerprints

The [2026-11-27 manifest](../evidence/issuer-source-hashes.json) lists the public sources mapped to the six-product table, with raw-response SHA-256 and byte counts where curl returned the document. It preserves the earlier BENJI PDF and decoded BUIDL distributor post hashes. The issuer-issued PR Newswire copy fingerprints the Securitize/Ethena launch that returned HTTP 403 at the canonical investor-relations URL. Circle’s product FAQ was readable in the public text view and returned HTTP 403 to curl. The hashed Circle launch and support pages supply the timing and access evidence. The manifest records unavailable downloads explicitly, including the Google offering folder and the SEC pages. BENJI’s issuer PDF supplies the prospectus text and the two Form D filings supply identity and offering context. Private terms remain unverified.

From the repository root, the following commands independently check the exact BENJI and BUIDL bytes.

```bash
set -o pipefail
curl -fsSL https://www.franklintempleton.com/forms-literature/download-preview/9001-P |
  sha256sum
curl -fsSL https://forum.arbitrum.foundation/t/securitize-markets-buidl-step-application/23652.json |
  jq -r '.post_stream.posts[] | select(.post_number == 3) | .cooked' |
  sha256sum
```

For other successful entries compare `curl -fsSL URL | sha256sum` against the manifest. For any live-read restriction, use the listed publisher alternative and the [passage checks](#six-product-source-checks).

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
| [USTB token implementation source and runtime](https://eth.blockscout.com/api/v2/smart-contracts/0xb3ac55dd09aa70e9bfbb12f45cd38a1f1597588c) · explorer verification 2026-07-21 | Contract source supplied via a third-party explorer. `offchainRedeem` checks the caller, burns tokens held by that caller and emits `OffchainRedeem`. The historical proxy slot points to this implementation at all three named positive USTB blocks. The source also shows `Bridge` with destination chain ID zero for book entry, self-address transfer burns that can emit `OffchainRedeem`, and the distinct `AdminBurn` marker. |
| [OUSG manager transaction list](https://eth.blockscout.com/api/v2/addresses/0x93358db73b6cd4b98d89c8f5f230e81a95c2643a/transactions), [RedemptionIdle transaction list](https://eth.blockscout.com/api/v2/addresses/0x4c21b7577c8fe8b0b0669165ee7c8f67fa1454cf/transactions), [USTB token transaction list](https://eth.blockscout.com/api/v2/addresses/0x43415eb6ff9db7e26a15b704e7a3edce97d31c4e/transactions) | Secondary discovery indexes. Live lists move. Individual receipt and block IDs are fixed in [Results](RESULTS.md) and the [receipt fixture](../evidence/kill-test.json). |
| [PublicNode Ethereum RPC](https://ethereum-rpc.publicnode.com), [dRPC Ethereum RPC](https://eth.drpc.org) | Public delivery of primary Ethereum ledger and state data. PublicNode supplies transaction, receipt and block. dRPC supplies block-hash cross-checks, historical code, implementation slots, token decimals and bounded event lookups. [Reproduction commands](METHOD.md#reproduce). |

The runtime and source pins are in [the fixture](../evidence/kill-test.json). A runtime byte comparison corroborates Blockscout's reported deployment association. Source verification status is the explorer's reported partial match.

## Individual source checks

Run from the repository root. The live case commands in [Method](METHOD.md#reproduce) check the individual receipts and historical code pins. The following reads expose the issuer claims and the source statements to inspect independently.

```sh
curl -fsSL https://docs.ondo.finance/addresses.md | sed -n '/^## OUSG/,/^## /p'
curl -fsSL https://docs.ondo.finance/qualified-access-products/ousg/redeeming.md | rg 'atomic transaction|non-instant redemptions'
curl -fsSL https://docs.ondo.finance/qualified-access-products/ousg/instant-limits.md | rg 'Individual Limit|Global Limit|availability of USDC'
curl -fsSL https://docs.superstate.com/investors/smart-contracts.md | sed -n '/tab title="Ethereum Mainnet"/,/endtab/p'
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
| [dRPC Ethereum RPC](https://eth.drpc.org), [BlockPI Ethereum RPC](https://ethereum.public.blockpi.network/v1/rpc/public) | Public delivery of primary ledger data. Both supplied finalized headers, historical block pins, and the matching mint/burn log sets. dRPC supplied the full transactions and receipts for the logger backfill. For the two USTB windows the providers agreed on all 16 selected and 22 reviewer-window burn logs. PublicNode supplied their transactions, block timestamps and full receipts. dRPC rejected trial ranges of 512 blocks and larger, and accepted the 100-block production chunks. |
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

The following raw RPC check bypasses the classifier and displays the routed receipt's share ingress, manager payment, burn, manager completion and onward movements. Cross-check the emitters, indexed addresses and data against [Results](RESULTS.md#historical-kill-test-passed-for-two-distinct-funds).

```sh
python - <<'PY'
from scripts.kill_test import PUBLICNODE, rpc

txid = "0x042441f7569313764e6aaaab76319552a11a71d6580da8b37b43621a91629e26"
tx = rpc(PUBLICNODE, "eth_getTransactionByHash", txid)
receipt = rpc(PUBLICNODE, "eth_getTransactionReceipt", txid)
assert receipt["transactionHash"] == txid and receipt["status"] == "0x1"
assert int(receipt["blockNumber"], 16) == 26499700
print(tx["from"], tx["to"], receipt["blockHash"])
for log in receipt["logs"]:
    index = int(log["logIndex"], 16)
    if index in {275, 276, 277, 278, 279, 280, 282}:
        print(index, log["address"], log["topics"], log["data"])
PY
```

## Prior-art dashboards and delayed screen

Accessed 2026-11-27 UTC. These pages are primary sources for their own published displays.

- [RWA.xyz Treasury Funds](https://app.rwa.xyz/treasuries) lists aggregate flows, transfer volume and holders. It is a third-party aggregator for underlying fund facts.
- [Superstate USTB dashboard](https://superstate.com/assets/ustb) publishes NAV, AUM and network/book-entry balances.
- [Ondo OUSG dashboard](https://ondo.finance/ousg) publishes TVL, portfolio composition and attestation links.

### Shared burn and credit evidence

The first November 27 historical build used Tenderly alongside BlockPI for logs and headers and alongside Nodies for historical calls, with Tenderly supplying intermediary contract state. The original brief prohibited Tenderly, including public or keyless use. The publication scrub omitted that restriction. The corrected verifier uses the feeds below and compares fresh reads to the ledger evidence. The prior run remains attributed to its original sources.

- [dRPC](https://eth.drpc.org) and [BlockPI](https://ethereum.public.blockpi.network/v1/rpc/public) cover the shared Ethereum burn census and headers, recipient-agnostic USDC searches, destination audits and the bounded vault follow-up. They also supplied the original USTB ranges and same-wallet credit control.
- dRPC and [Nodies](https://eth-pokt.nodies.app) supply independent historical calls for oracle price and precision and the USDC minter role. dRPC supplies historical intermediary slots and runtime, with block hashes checked against the receipt pins and runtime checked against Blockscout.
- [PublicNode](https://ethereum-rpc.publicnode.com) supplies transaction, receipt and block data. The pins retain only the receipt fields and events used in the analysis. The bounded USDC searches retain counts and fingerprints of all normalized transfers plus the hits, so checking the full population requires live reads. PublicNode returns no receipt for transactions older than about a week. Candidate receipts for the nine earliest burns' credits came from dRPC or Nodies, tried in that fixed order after PublicNode.

[Rerun and comparison commands](METHOD.md#shared-burn-census-and-cross-wallet-search) · [Compressed burn inputs](../evidence/study-burns.json.gz) · [Credit and deployment pin](../evidence/ustb-cross-wallet.json).

The November 27 permitted-feed rerun matched both minimized pins. All four live modes reproduced the offline report byte for byte. The minimized evidence files have the following digests.

```text
372e57ad7c9f4a83ce5dc6a857793f7e04e5e483c4480c1710810dd280d785d7  evidence/study-burns.json.gz
cc9d6bf01d60f533b7c9d3dd164a313002be999fdbe31738eec63f42f2b1c15a  evidence/ustb-cross-wallet.json
```

### Intermediary contracts

- **Midas**, checked November 27, 2026. The [official Ethereum mTBILL registry](https://docs.midas.app/resources/smart-contracts-registry#ethereum) names the mTBILL token and instant redemption vault `0x569d7dccbf6923350521ecbc28a555a500c4f0ec`. The registry was accessible in the public web text view. The shell request returned HTTP 403. The [verified vault implementation](https://eth.blockscout.com/address/0x489a797714708cf088d158714a376d8ff740d701?tab=contract) contains `RedemptionVaultWithUSTB._checkAndRedeemUSTB` and the inherited `ManageableVault.withdrawToken` guarded by `onlyVaultAdmin`. The [proxy](https://eth.blockscout.com/address/0x569d7dccbf6923350521ecbc28a555a500c4f0ec?tab=contract), runtime and two withdrawals identify the onchain actor and action. The registry supplies product identity.
- **Frax**, checked November 27, 2026. [FraxNet's coordinator documentation](https://docs.frax.com/fraxnet/contracts/rwaRedemptionCoordinator) describes frxUSD → RWA → USDC and the [official custodian registry](https://github.com/FraxFinance/docs/blob/master/pages/fraxnet/addresses/fraxnet-custodians.mdx) names the Ethereum frxUSD-USTB custodian. The [verified implementation](https://eth.blockscout.com/address/0x941be12d710f6333ffc8c8e1eded53b329fd3ee7?tab=contract) and archived EIP-1967 state link `RWARedemptionCoordinator` to the [coordinator proxy](https://eth.blockscout.com/address/0x19d7df1387e7722fccce2aab4b7ffc72e6592934?tab=contract). The receipt at block 26,489,090 supplies the specific frxUSD, USTB and USDC legs.
- **USDC role**, checked November 27, 2026. [Circle's Solidity source](https://github.com/circlefin/stablecoin-evm/blob/master/contracts/v1/FiatTokenV1.sol) defines `isMinter(address)`. The corrected verifier compares the historical return value from dRPC and Nodies for the observed USDC sender at the credit blocks. That is an onchain permission. The payer's corporate identity and authorization for any specific USTB redemption remain unverified.
- **Dust label**, checked November 27, 2026. [Blockscout's contract record](https://eth.blockscout.com/api/v2/smart-contracts/0x774a36b3d29dbecd9582a9fa3918de2dca398807) identifies a `Poisoner` implementation behind the sender of six of the eight dust credits. This explorer label is ancillary. The dust classification uses canonical USDC transfer amounts in the historical pin. A similar-looking sender supplies the other two dust credits.

```sh
python -m scripts.verify_redemption_study --live contracts
curl -fsS https://eth.blockscout.com/api/v2/smart-contracts/0x774a36b3d29dbecd9582a9fa3918de2dca398807 |
  jq '.implementations[] | {address_hash, name}'
```

## Six-product source mapping

Read 2026-11-26 UTC. Each subsection maps to the corresponding [results row](RESULTS.md#six-product-route-comparison-as-of-2026-11-26). Quoted search markers in the commands locate the relevant passages. Undated guides describe operations at the time of access. Launch statements establish the operator's description at launch.

### BENJI

- **Public fund terms.** Franklin Templeton's [Aug. 1, 2026 EDGAR prospectus](https://www.sec.gov/Archives/edgar/data/1786958/000165558926000970/c485bpos.htm), also available as the [issuer PDF](https://www.franklintempleton.com/forms-literature/download-preview/9001-P). Read printed pp. 36–37 (Selling Shares), 42–43 (Calculating Share Price) and 44–45 (Additional Policies). These pin request entry, normal business-day processing, next computed NAV, normal close, payment rail and timing, and exceptions. The PDF identifies itself as `9001 P 08/26`. SHA-256 of the served PDF: `93e2fe9eb41bea0186ad0c233a156a866ecdd0126858bee1ca5f13f8d23155d8`.
- **Issuer and registry.** [Franklin USDC conversion launch](https://www.franklintempleton.com/press-releases/news-room/2024/franklin-templeton-enables-usdc-conversions-on-benji-investments-platform), 2024-06-06, describes eligibility and Zero Hash conversion of USD proceeds. The undated [Benji DevHub contract registry](https://digitalassets.franklintempleton.com/benji/benji-contracts/) identifies Ethereum BENJI as `0xFA77edca23Da53456c26BFe6b87C38Ef3dc7Da19`. The prospectus separately describes the transfer agent's blockchain-integrated record and its ability to correct it.

### BUIDL

- **Distributor description.** Securitize Markets' [2025-03-20 updated STEP submission, post 3](https://forum.arbitrum.foundation/t/securitize-markets-buidl-step-application/23652/3), questions 7, 9 and 11. Primary for the distributor's stated workflow. Includes the redemption-wallet transfer, the agent's finality and recordkeeping conditions, cutoff, wire processing and account-of-record payment, the $250,000 minimum except on full redemption, and discretionary Circle access. The post's overview describes daily USD or USDC redemption and the detailed flow specifies the USD wire clock. It gives no separate primary USDC processing timeline. The submission names the PPM and signed subscriptions. Their current text was outside the public evidence checked. The [public Form D/A filing index](https://www.sec.gov/Archives/edgar/data/2013810/000201381026000002/0002013810-26-000002-index.htm) identifies the issuer and exempt offering. It supplies no wire terms. SHA-256 of post 3's decoded `cooked` HTML plus the newline emitted by `jq -r`: `749510201e5bf53e5d01aa219ece56f28a97373423ec27df6ccc8f56454a525e`.
- **Route operators.** [Circle's 2024-04-11 facility announcement](https://www.circle.com/pressroom/circle-announces-usdc-smart-contract-for-transfers-by-blackrocks-buidl-fund-investors) identifies a secondary purchase. [Uniswap Labs and Securitize's 2026-02-11 release](https://blog.uniswap.org/unlocking-defi-liquidity-for-buidl) identifies bilateral RFQ trades for whitelisted parties. [Securitize and Ethena's 2026-11-12 launch](https://investors.securitize.io/news/news-details/2026/Securitize-and-Ethena-Launch-100-Million-Liquidity-Facility-for-BlackRocks-BUIDL/) ([issuer-issued distribution copy](https://www.prnewswire.com/news-releases/securitize-and-ethena-launch-100-million-liquidity-facility-for-blackrocks-buidl-302937776.html)) describes two-way, around-the-clock exchange between BUIDL and supported stablecoins, subject to capacity and availability. The launch describes the exchange leg. It provides no evidence of a separate fund-level burn or underlying liquidation.

### USYC

- **Issuer timing and access.** [Circle USYC FAQ](https://www.circle.com/usyc), undated, sections on speed below and above capacity, currency and eligibility. Capacity tiers are stated operations. The page directs readers to request fund documentation. [Circle's 2025-10-01 Solana launch](https://www.circle.com/blog/usyc-now-available-on-solana) independently records both approximate timing tiers in its integration guidance. [Circle redemption support](https://help.circle.com/support/en/usyc-subscription-redemption-and-functionality-explained?id=kb_article_view&sysparm_article=KB0010561) describes permissioned wallets, the administrator's register and Teller liquidity, and places the 2 p.m. EST cutoff under manual subscriptions.
- **Route and registry.** [Circle's Teller quickstart](https://developers.circle.com/tokenized/usyc/subscribe-and-redeem.md) identifies `redeem(uint256,address,address)` with distinct receiver and holding-account fields in its testnet example. The [mainnet registry](https://developers.circle.com/tokenized/usyc/smart-contracts.md) pins the Ethereum token `0x136471a34f6ef19fE571EFFC1CA711fdb8E49f2b` and Teller `0xeE35F963BFC71b51eC95147f26c030D674ea30e6` and lists separate BSC/Ethereum Cross Chain Tellers. Registry SHA-256: `2e7164e768eaf3a8ffcef90021ce53364224d4b98904cadea7df41c652d6f425`.

### USDY

- **Issuer timing, rail and terms scope.** [USDY Basics](https://docs.ondo.finance/general-access-products/usdy/basics.md), under Redeeming, distinguishes the legacy LLC non-US wire from the BVI issuer's USDC route. SHA-256: `836aefa238f2ff5f262a314d15bbec1c33553e0432cb15131a0442b67f9c5f7b`. [USDY Important Notes](https://docs.ondo.finance/general-access-products/usdy/important-notes.md) identifies the current BVI issuer. The [2026-11-03 continuous-pricing announcement](https://ondo.finance/blog/usdy-continuous-pricing) confirms instant route access subject to downtime. The [Rate Limits page](https://docs.ondo.finance/general-access-products/usdy/rate-limits.md) ties instant capacity to ready liquidity and lists manual and sunsetting networks. SHA-256: `09969e3b793dc600a93e7eadfb13e6d9be6fc763e92f71febdd35a72c8f43a00`.
- **Eligibility.** Ondo’s [USDY Eligibility](https://docs.ondo.finance/general-access-products/usdy/eligibility.md) lists prohibited jurisdictions and U.S. persons, jurisdiction-specific issuance criteria for qualified or professional investors, and KYC and contractual criteria. SHA-256: `5b098a99fd57f1e33af065a3e55bcbc93630ffd7edbc2ddbc563ecd949a7c67f`.
- **Route and registry.** [InstantManager integration](https://docs.ondo.finance/developer-guides/usdy-instant-manager-integration.md) identifies required registry enrollment, the `redeem` call, and the network-specific payout assets. SHA-256: `98bf98faad0a5c95f3700f148d8ece3cf9f98edf1db3e39bd14395679532443d`. [Ondo's contract registry](https://docs.ondo.finance/addresses.md#usdy) pins Ethereum USDY `0x96F6eF951840721AdBF46Ac996b59E0235CB985C` and USDY_InstantManager `0xa42613C243b67BF6194Ac327795b926B4b491f15`, and labels the old USDYManager deprecated.
- **Legal search limits.** The [2024 LLC application](https://forum.arbitrum.foundation/t/ondo-finance-usdy-llc-step-application/23593) is a primary historical operating statement. Its five-business-day wire processing description is tied to receipt of both a request and valid wire instructions at the time. The current USDY Basics guide supplies no corresponding timeline. The [public BVI base prospectus dated Nov. 11, 2025](https://www.mfsa.mt/wp-content/uploads/2025/12/Ondo-Global-Markets-BVI-Limited-Base-Prospectus-Document-dated-11-November-2025.pdf) did not identify USDY in the text checked. USDY-specific offering and legacy agreement timing remain unresolved.

### OUSG

- **Issuer timing and access.** [Overview](https://docs.ondo.finance/qualified-access-products/ousg/overview.md) gives the instant access schedule. [Technical](https://docs.ondo.finance/qualified-access-products/ousg/technical.md) restricts the documented instant deployment to Ethereum mainnet. Technical SHA-256: `717f0765003937ae50c4be019ef10a8442cdab1ab6d590a814d0c6e80efb6ba1`. [Redeeming](https://docs.ondo.finance/qualified-access-products/ousg/redeeming.md), [Instant Limits](https://docs.ondo.finance/qualified-access-products/ousg/instant-limits.md) and [Other](https://docs.ondo.finance/qualified-access-products/ousg/other.md#what-is-a-business-day) pin atomic USDC, liquidity and caps, 4 p.m. ET standard timing, and NYSE business days. The Redeeming and [Investing](https://docs.ondo.finance/qualified-access-products/ousg/investing.md) guides give $5,000 instant and $50,000 non-instant redemption minimums. The Redeeming guide mentions an initial small non-instant test by arrangement. The Investing guide’s separate non-instant investment minimum is $100,000.
- **Offering and receipt.** [Important Notes](https://docs.ondo.finance/qualified-access-products/ousg/important-notes.md) states eligibility requires both accreditation and qualified purchaser status. The Investing guide links [Ondo’s published offering-document folder](https://drive.google.com/drive/folders/1ox0c69HXKSOmAOYp0QT2YeMolZMxhhng?usp=sharing). Unauthenticated fetches of the folder returned a Google sign-in page, and the embedded folder view returned HTTP 401. This review verified the issuer’s link and public operating guides. Folder contents and the PPM, partnership agreement and investor-specific governing terms remain unverified. [Ondo I LP's Form D/A](https://www.sec.gov/Archives/edgar/data/1957431/000195743125000001/xslFormDX01/primary_doc.xml) identifies the private offering, with redemption terms unverified. See [registry, implementation and receipt sources](#code-and-chain) and [pinned replay](METHOD.md#reproduce) for the observed route.

### USTB

- **Manager and transfer agent.** [Invesco's product page](https://www.invesco.com/us/en/institutional/strategies/money-market-and-liquidity/ustb.html) identifies the current fund and its USD/USDC rails. Superstate's [Invesco USTB guide](https://docs.superstate.com/investors/tokenized-funds/available-funds/invesco-ustb.md) supplies the 1 p.m. ET USD cutoff, immediate USDC subject to liquidity including non-business days, supported networks, and location of fund documents in its portal. Guide SHA-256: `39cae020358022bd38a691d17cb3576cc36962641961943f56f8a405e6d37456`.
- **Mechanics and terms status.** The [redeem guide](https://docs.superstate.com/investors/tokenized-funds/redeem.md), [contract guide](https://docs.superstate.com/investors/smart-contracts.md) and [public risk disclosures](https://superstate.com/assets/ustb#disclaimers) distinguish portal destination and regular initiation from the Ethereum protocol payout. The risk disclosure describes the affiliated liquidity facility and dynamic limits and refers to the offering memorandum. See [historical code and receipts](#code-and-chain).

### Framing

- **Research.** [Du, Sonawane and Watsky, FEDS Note, 2025-12-17](https://www.federalreserve.gov/econres/notes/feds-notes/in-the-shadow-of-bank-run-lessons-from-the-silicon-valley-bank-failure-and-its-impact-on-stablecoins-20251217.html), Summary and §1. Primary staff analysis of the March 2023 USDC event. It distinguishes the weekend suspension of primary operations, the Sunday backstop announcement while primary markets were closed, and Monday redemption processing. This project uses the distinction as an analogy.
- **Regulatory date.** [OCC final rule, 91 FR 67000, published 2026-10-23](https://www.govinfo.gov/content/pkg/FR-2026-10-23/html/2026-21706.htm), DATES and §III, gives Jan. 18, 2027 for the Act and the OCC implementing rule. [Pub. L. 119-27 §20](https://www.govinfo.gov/content/pkg/PLAW-119publ27/pdf/PLAW-119publ27.pdf) states the effective-date formula. The OCC rule concerns payment stablecoins and related activities under its jurisdiction. The date supplies no timing premise for this redemption comparison.

## Six-product source checks

Run from the repo root with `curl`, `rg`, `jq` and Poppler's `pdftotext`. Use `set -o pipefail` in Bash to surface fetch failures. HTML commands print short text markers. The linked sections above supply the surrounding conditions. The SEC filing, Franklin's conversion announcement and Circle's product FAQ were checked in the web reader. These commands use Franklin's prospectus PDF of the same date and Circle's own launch guidance for independent reads of the corresponding terms and timing tiers.

```bash
# BENJI
curl -fsSL https://www.franklintempleton.com/forms-literature/download-preview/9001-P |
  pdftotext -layout - - |
  rg -i 'Prospectus August 1, 2026|normal business hours|within seven days|ACH or Fed Wire|next business day|normally closes for business'
curl -fsSL https://digitalassets.franklintempleton.com/benji/benji-contracts/ |
  rg -oi '0xFA77edca23Da53456c26BFe6b87C38Ef3dc7Da19' | sort -u

# BUIDL
curl -fsSL https://forum.arbitrum.foundation/t/securitize-markets-buidl-step-application/23652.json |
  jq -r '.post_stream.posts[] | select(.post_number == 3) | .created_at, .cooked' |
  rg -oi '2025-03-20|8:00 a\.m\. and 3:00 p\.m\. New York time|next operating day|same day processing of the wire payment|best-efforts basis|redeem daily via USD or USDC|full redemption|at least .{0,8}250,000|sole discretion of Circle' | sort -u
curl -fsSL https://www.circle.com/pressroom/circle-announces-usdc-smart-contract-for-transfers-by-blackrocks-buidl-fund-investors |
  rg -oi 'on the secondary market' | sort -u
curl -fsSL https://blog.uniswap.org/unlocking-defi-liquidity-for-buidl |
  rg -oi 'swap BUIDL bilaterally' | sort -u
curl -fsSL https://www.prnewswire.com/news-releases/securitize-and-ethena-launch-100-million-liquidity-facility-for-blackrocks-buidl-302937776.html |
  rg -oi 'facility now live|supported stablecoins|subject to facility terms, capacity and availability' | sort -u

# USYC
curl -fsSL https://www.circle.com/blog/usyc-now-available-on-solana |
  rg -oi 'within a block|T\+0 or T\+1' | sort -u
curl -fsSL https://developers.circle.com/tokenized/usyc/subscribe-and-redeem.md |
  rg 'function redeem\(|handles USYC subscriptions'
curl -fsSL https://developers.circle.com/tokenized/usyc/smart-contracts.md |
  rg -i 'ethereum.*(ee35f963|136471a34)'

# USDY
curl -fsSL https://docs.ondo.finance/general-access-products/usdy/eligibility.md |
  rg 'US persons|Jurisdiction-Based Restrictions|know-your-customer'
curl -fsSL https://docs.ondo.finance/general-access-products/usdy/basics.md |
  rg 'BVI|bank wire to non-US'
curl -fsSL https://docs.ondo.finance/general-access-products/usdy/rate-limits.md |
  rg 'Instant networks|Manual networks|Ethereum|BSC|Tempo|sunset|available onchain liquidity'
curl -fsSL https://docs.ondo.finance/developer-guides/usdy-instant-manager-integration.md |
  rg 'OndoIDRegistry|USDC on Ethereum|Rate limits and minimums'
curl -fsSL https://ondo.finance/blog/usdy-continuous-pricing |
  rg -oi 'datePublished.{0,32}|scheduled maintenance and other occasional downtimes' | sort -u

# OUSG
curl -fsSL https://docs.ondo.finance/qualified-access-products/ousg/redeeming.md |
  rg 'atomic transaction|4pm ET|next .*Business Day|minimum for instant redemptions'
curl -fsSL https://docs.ondo.finance/qualified-access-products/ousg/investing.md |
  rg 'minimum investment and redemption|drive.google.com/drive/folders'
curl -fsSL https://docs.ondo.finance/qualified-access-products/ousg/technical.md |
  rg 'only available on mainnet Ethereum'
curl -fsSL https://docs.ondo.finance/qualified-access-products/ousg/other.md |
  rg 'New York Stock Exchange is open'
python scripts/kill_test.py --case ousg

# USTB
curl -fsSL https://docs.superstate.com/investors/tokenized-funds/available-funds/invesco-ustb.md |
  rg 'before 1pm ET|available liquidity|Fund documents'
curl -fsSL https://docs.superstate.com/investors/tokenized-funds/redeem.md |
  rg 'offchainRedeem|USD|USDC'
curl -fsSL https://docs.superstate.com/investors/smart-contracts.md |
  rg -i 'receive usdc in one transaction|4c21b757'
python scripts/kill_test.py --case ustb
python scripts/kill_test.py --case ustb-default
python scripts/kill_test.py --case ustb-offchain
```

```bash
curl -fsSL https://www.federalreserve.gov/econres/notes/feds-notes/in-the-shadow-of-bank-run-lessons-from-the-silicon-valley-bank-failure-and-its-impact-on-stablecoins-20251217.html |
  rg -oi 'December 17, 2025|recovered sharply after the backstop announcement|began processing redemptions on Monday' | sort -u
curl -fsSL https://www.govinfo.gov/content/pkg/FR-2026-10-23/html/2026-21706.htm |
  rg -ao 'DATES: The final rule is effective on January 18, 2027|18 months after enactment|120 days after' | sort -u
```
