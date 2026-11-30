# Deal Analysis — Sun Belt value-add multifamily syndication
*Produced by the passive-deal-screener skill from the deal in `input.md`. Illustrative example; figures route to the `references/` files, not memory.*

**Verdict: Pursue with conditions.** This is a financing story (`EQUITY-06` + `GEN-08` + `GEN-07`). About three-quarters of the projected profit arrives at sale, priced at a 5.0% exit cap that sits 50bps below the 5.5% going-in cap, and the deal carries floating-rate bridge debt with no disclosed leverage, maturity or rate cap. It is worth more diligence only if the return survives a flat exit cap and the debt terms hold up.

*Screening output only, not investment advice.*

Confidence tags: 🟢 stated, or from a reference · 🟡 inferred · 🔴 assumed or unverifiable.

---

## 1. Deal Snapshot

| Field | Value |
|---|---|
| Asset class | Multifamily, value-add 🟢 |
| Deal type | Equity syndication (single asset, 280 units) 🟢 |
| Sponsor | Not stated |
| Geography | "Sun Belt". Metro and submarket not stated |
| Minimum investment | Not stated |
| Hold | 5 years 🟢, at the short end of the 5–7 yr category norm (`01`) |
| Raise | $50M equity 🟢, about $178.6k of equity per unit 🟡 (arithmetic). Purchase price, total capitalization and leverage are not stated |
| Claimed return | 16% IRR / 2.0x equity multiple 🟢. **Not stated whether this is gross (deal level) or net to LP** |
| Business plan | Interior renovations plus rent increases 🟢. Renovation budget and assumed rent premium not stated |
| Waterfall | 8% pref, 20% promote, American (deal-by-deal) 🟢. Catch-up, clawback, and whether the pref is cumulative or compounding are not stated |
| Cap rates | 5.5% going-in, 5.0% exit 🟢 |
| Debt | Bridge, floating rate 🟢. LTV/LTC, spread, maturity, extensions and rate cap are not stated |
| Fees | 2% acquisition, 1.5% annual asset management, 1% disposition 🟢. The basis for each (equity vs. price) is not stated |
| Sponsor track record | "30% IRR across prior deals" 🔴 (unverified, basis not stated) |
| Distribution schedule | Not stated |
| GP co-invest | Not stated |

---

## 2. Return Stress-Test

**Swing assumptions, in order of impact:** (1) **exit cap rate**, (2) **floating-rate path plus rate cap and maturity**, meaning whether the bridge loan can be held or refinanced to a year-5 sale, and (3) **whether the renovation rent premium is achieved** in an unnamed Sun Belt submarket.

**Gross vs. net is the first unknown.** The 16% IRR has no stated basis. Comparing it to anything requires a net-to-LP figure (contract rule 2):

- **If 16% is already net to LP:** it sits inside the value-add *target* band (14–18%) and above the *realized* band (12–15% blended) in `01` 🟢. The realized median in the Preqin dispersion data is 12.4% net, with a 12.2-point interquartile range 🟢 (`05`). 16% is a top-quartile-shaped claim, and top quartile is a narrow door.
- **If 16% is gross:** `fee_drag_calculator.py` gives **≈11.4% net to LP**, assuming a 100% catch-up. It gives ≈12.3% with no catch-up. See §4.

**Scenarios (5-yr lock-up, VNQ comparator, `benchmark_comparator.py`):**

| Case | What has to happen | Net to LP | vs. VNQ (4.92% 10yr) | Illiquidity hurdle (5 yr: ~300–400bps) |
|---|---|---|---|---|
| **Bull** | Rent premiums beat plan, the 5.0% exit cap is achieved, and floating rates fall | Above sponsor case; not quantifiable from disclosure | — | The pro forma has already spent the main bull lever (cap compression). Remaining upside depends on operations and rates |
| **Base (sponsor)**, read as net | Pro forma delivered exactly | 16.0% 🟢 | +1,108bps | **Clears comfortably** |
| **Base (sponsor)**, read as gross | Pro forma delivered; fees and promote come out | ≈11.4% 🟡 (≈12.3% with no catch-up) | +644bps (+739) | **Clears comfortably**, and ≈618bps over the 10yr Treasury (5.18%) |
| **Bear (illustrative)** | Exit at or above the 5.5% going-in cap, rates stay elevated, extension costs bite. Property-level gross IRR assumed to fall to ~10% 🔴 | ≈6.2% 🔴 | +126bps | **THIN / FAILS.** Only ≈100bps over the 10yr Treasury |
| **Deep bear (illustrative)** | Same, with gross falling to ~7% 🔴 | ≈4.9% 🔴 | −6bps | **FAILS.** Trails the liquid REIT index and the risk-free 10yr |

The bear-case gross inputs are 🔴 illustrations. The deal does not disclose leverage, so the real IRR at a flat exit cap cannot be computed here. That figure is the single most important number to get from the GP (`Q-DS-01`, `Q-EXIT-01`). The asset-level arithmetic that *is* computable from the stated caps, holding NOI constant 🟡:

- Exit at **5.5%** (flat to going-in): sale value **≈9.1% lower** than at the underwritten 5.0%.
- Exit at **6.0%**: sale value **≈16.7% lower**.
- Leverage multiplies those losses in equity terms. With bridge debt typically making up most of the capital stack, a single-digit fall in property value becomes a multiple of that hit to LP equity. The exact factor depends on the undisclosed LTV.

**Two reference-grounded reads on the exit cap:**
- The underwritten **5.0% exit cap is below today's 10yr Treasury (5.18%)** 🟢 (`05` / FRED snapshot). The pro forma assumes a year-5 buyer will accept an unlevered yield below the current risk-free rate.
- At this snapshot the 10yr Treasury out-yields VNQ's trailing 10yr return (5.18% vs. 4.92%) 🟢. For this deal the Treasury, not the REIT index, is the tighter floor.

**Benchmark conclusion.** On the sponsor's numbers (net or gross) the deal clears the VNQ hurdle plus a 5-yr illiquidity premium by a wide margin. The clearance depends on the exit cap. In the illustrative flat-cap bear case the LP is barely paid above a liquid Treasury for a 5-year lock-up. Clearing the hurdle is necessary, not sufficient.

---

## 3. Where LP Returns Come From

**Flag: the return is >60% exit-driven and partly leverage- and cap-compression-driven (contract rules 3–4).**

- **Exit dependence 🟡.** A 2.0x multiple paid entirely at exit, with *zero* interim cash, produces a **14.9% IRR** over 5 years (arithmetic). **14.9 of the 16 headline points need no operating cash flow at all.** If distributions are level, a 16% / 2.0x / 5-yr profile implies about 5.3% average annual cash yield and a ≈1.73x terminal payment. That puts **≈27% of profit in interim cash flow and ≈73% at exit**, above the 60% line in `GEN-08`. The distribution schedule is undisclosed (`GEN-11`), so the split is inferred. Any value-add ramp, with lower early distributions, keeps the exit share high.
- **Cap compression 🟡.** Moving from a 5.5% to a 5.0% cap lifts sale value by 10% with no NOI change. Unlevered, that is ≈1.9%/yr of return over 5 years that comes from the market's pricing rather than from operations. Leverage amplifies it.
- **Unlevered overlay 🟢/🟡.** Institutional private RE (NCREIF NPI) returned **5.00%** over the trailing four quarters, almost all income (Q2 2026: 1.17% income, 0.12% appreciation). Residential returned 5.3% in 2025 (`05`). The deal's 5.5% going-in cap is its in-place unlevered yield, which is consistent with that baseline. If 16% is the LP figure, **roughly 10.5–11 points must come from leverage, renovation-driven NOI growth and cap compression together**. The operating piece, the renovation premium, is the only part of that stack the sponsor controls, and it is undisclosed.
- **Leverage may cost more than the asset yields at entry 🟡.** The 3-month T-bill alone is 4.24% (`05`). Any bridge spread above ≈126bps puts the all-in floating rate above the 5.5% going-in cap. That is negative leverage at entry: debt reduces cash yield until renovations lift NOI. It also explains why the return has to come from the exit.

**Read:** the business plan is operational (renovate and raise rents), but the *headline return* is a sale-price bet levered on floating debt. Cited: `GEN-08`, `EQUITY-06`, `GEN-07`, `GEN-11`.

---

## 4. Fee Stack Summary

| Fee | Stated | `02` norm (equity syndication) | Read |
|---|---|---|---|
| Acquisition | 2% 🟢 | 1–2% of equity, or 0.5–1.5% of price; aggressive >2.5% of equity or >2% of price | Top of the range on equity. **At the aggressive line if charged on purchase price.** Basis not stated |
| Asset management | 1.5% annual 🟢 | 1–2% of equity, annual; aggressive >2.5% | In range. Basis (equity raised vs. invested) not stated |
| Disposition | 1% 🟢 | 0.5–1% of sale price; aggressive >1.5% | Top of the range. Check it does not stack with brokerage |
| Promote | 20% over 8% pref 🟢 | 15–30% over 6–10% pref | In range. Not "high" under `02` |
| Catch-up | Not stated | 50 / 80 / 100% common | Undisclosed lever |
| Loan placement | Not stated | 0.5–1.5% of loan per event | Bridge debt usually carries one. **Absent ≠ not charged** |
| Refinance | Not stated | 0.5–1% of new loan | Relevant if bridge is refinanced before sale |
| Construction management | Not stated | 3–5% of hard costs | Common on renovation plans. Absent from disclosure |
| Admin / IR | Not stated | 0.1–0.5% of equity, or $1–3k/LP | Absent from disclosure |

**Gross-to-net drag: ≈464 bps/yr** (`fee_drag_calculator.py`: 16% gross → 11.36% net, 5-yr hold). Of that, 150bps is recurring fees, 60bps is one-time fees and 254bps is promote.
- **ASSUMED input:** catch-up at 100% (the script default). With no catch-up the drag is ≈369bps (net ≈12.3%). The undisclosed catch-up alone moves the LP's net by ≈95bps/yr. That is a §6 gap.
- Undisclosed fees (loan placement, refinance, construction management, admin) were passed as **0**. **The 464bps is a floor, not an estimate.** Each missing line adds drag.
- The script models one-time fees on an equity basis. A 1% fee on *sale price* is several times larger in equity terms on a levered asset, and so is a 2% acquisition fee charged on *purchase price*. The 60bps one-time line likely **understates** 🟡.
- In dollars, on the equity basis 🟡: acquisition ≈$1.0M at close, plus asset management ≈$750k/yr (≈$3.75M over 5 years). That is ≈$4.75M paid to the GP regardless of LP outcome, before disposition and promote.
- Promote at a weak outcome: with a **simple** pref, the script shows the GP still earning some promote at a 7% gross IRR, which is below the 8% pref rate. Whether the pref is cumulative and compounding is a real-money term, not boilerplate (`EQUITY-05`, `Q-FEE-04`).

---

## 5. Red Flags

**RED**
- **`EQUITY-06` (exit cap below going-in) 🟢.** The 5.0% exit sits 50bps under the 5.5% entry and below today's 5.18% 10yr Treasury. Unproven cap compression is built into the headline IRR. LP exposure: ≈9.1% of sale value disappears at a flat cap, magnified by leverage in equity terms. → `Q-EXIT-01`, `Q-DS-01`
- **`GEN-08` (exit-dependent IRR) 🟡.** ≈73% of profit lands at exit, and 14.9 of 16 IRR points come from the 2.0x at sale alone. The return is a sale-price bet, not income. → `Q-DS-01`
- **`GEN-07` (financing story) 🟡.** The ≈5% unlevered NPI baseline vs. a 16% headline puts ≈11 points on leverage plus appreciation, layered on floating bridge debt that may be negative leverage at entry. The return breaks if rates stay high or the exit market reprices. → `Q-DS-02`

**Cluster:** `GEN-07` + `GEN-08` + `EQUITY-06` is the financing-story cluster named in `03`. The debt-side failure chain (`GEN-10` → `GEN-09` → `EQUITY-07`: cap expires, refi frozen, forced sale) cannot yet be tested, because no debt terms are disclosed. That chain is the 2022–24 pattern behind multifamily-syndication capital calls.

**YELLOW–RED (treat as RED until answered)**
- **`GEN-15` (missing financials) 🟢.** No rent roll, T-12 or debt terms were provided. The renovation-premium assumption cannot be checked against in-place rents. → `Q-RISK-03`

**YELLOW**
- **`GEN-11` (no distribution schedule) 🟢.** An IRR is quoted with no timing, and §3 infers a back-loaded profile. → `Q-DIST-01`
- **`GEN-13` (no sensitivity or downside case) 🟢.** A single-point 16% / 2.0x, with no exit-cap or rent sensitivity in what was shared. → `Q-DS-03`
- **`GEN-17` (essential category disclosure absent) 🟢.** Exit-cap sensitivity, refi assumptions and prior multifamily *exits* are all essential for this class per `01`, and all are absent. → `Q-DS-03`, `Q-EXIT-02`, `Q-GP-02`

**Probed, not fired.** These rest on undisclosed facts, so they are must-ask items, not flags:
- **`GEN-10` (rate cap expiry).** Floating bridge debt with no disclosed cap, strike or expiry. → `Q-RISK-02`
- **`GEN-09` / `EQUITY-07` (maturity inside hold / refi dependence).** The hold is stated (5 yr) but the loan maturity is not. A typical bridge term is not this loan's maturity. → `Q-RISK-01`, `Q-EXIT-02`
- **`EQUITY-01` / `EQUITY-02` (American waterfall / no clawback).** A 20% promote is within the `02` norm (not "high"), and with a single asset the cross-deal risk is limited. A clawback still matters if promote is paid on interim cash flow or a refi before final sale, and clawback terms are not stated. → `Q-FEE-03`
- **`EQUITY-03` (100% catch-up).** Catch-up is not stated. It moves LP net by ≈95bps/yr (§4). → `Q-FEE-03`
- **`EQUITY-05` (non-cumulative or simple pref).** Not stated. `EQUITY-04` does not fire, because an 8% pref meets the norm. → `Q-FEE-04`
- **`GEN-05` / `GEN-14` (GP-level or unrealized track record).** The "30% IRR" has no stated basis. Not fired on the facts, but under rule 5 it carries no evidentiary weight until restated as realized, net to LP (§7). → `Q-GP-02`
- **`GEN-01` (zero co-invest).** Not stated. → `Q-GP-01`
- **`GEN-02` (regulatory or litigation history).** Sponsor not named. → `Q-GP-03`
- **`GEN-06` (affiliate fee stacking).** Property management and construction management providers are not disclosed. → `Q-FEE-02`
- **`GEN-16` (no fee or waterfall disclosure).** Not fired, because headline fees and the waterfall type are disclosed. Fee bases, catch-up and missing fee lines remain open. → `Q-FEE-01`
- **`GEN-12` (T-3/T-6 only).** No financials shared yet. → `Q-RISK-03`
- **`GEN-18` (rent growth in a slowing or oversupplied submarket).** The rent-raise plan has no named submarket or supply data. → `Q-MKT-01`

---

## 6. Missing Disclosures

**Essential for multifamily value-add (`01`), absent:**
- Rent roll and **T-12 actuals**
- **Pro forma exit cap with sensitivity**
- **Debt structure and maturity:** LTV/LTC, index and spread, term, extension options and their tests, **rate cap strike, term and replacement cost**
- **Refi assumptions**, if any refinance precedes the sale
- **GP track record on prior multifamily exits**, realized and net to LP

**Fee and waterfall terms (`02`), absent:**
- Basis of the acquisition fee (equity vs. purchase price) and the asset management fee (equity raised vs. invested)
- **GP catch-up rate.** Run as ASSUMED 100% in §4; worth ≈95bps/yr to the LP
- **Clawback**, and whether interim or refi distributions can pay promote
- **Pref terms:** cumulative or non-cumulative, simple or compounding
- Split tiers above the 80/20, if any
- Loan placement, refinance, construction management and admin/IR fees. Passed as 0 in §4, so the drag figure is a floor
- Affiliated service providers and their rates

**Deal facts, absent:**
- Sponsor identity, metro and submarket, minimum investment
- Purchase price and price per unit, total capitalization
- Renovation budget and assumed rent premium, as return inputs
- Whether the 16% / 2.0x is **gross or net to LP**
- Projected distribution schedule; capital-call provisions
- GP co-investment amount and terms
- LP liquidity provisions before year 5

---

## 7. GP Alignment

- **Co-invest:** not stated. Whether there is cash at risk, on pari-passu terms, is unknown 🔴. → `Q-GP-01`
- **Track record: unverified 🔴.** "30% IRR across prior deals" does not say whether the figure is project-level, GP-level or net to LP. It does not say whether it is realized or marked, or which deals are included. For comparison, `01` puts realized value-add multifamily at 12–15% net, and the Preqin data shows a 12.4% median with a ~12-point interquartile spread 🟢. A 30% claim is roughly double the realized norm. That is consistent with project-level IRR, unrealized marks or selective presentation 🟡. **For screening purposes this is no track record** until it is restated as realized, net to LP, deal by deal, losers included (`GEN-05`, `GEN-14`).
- **Waterfall alignment:** an 8% pref and 20% promote sit within the `02` norm 🟢. American structure on a single asset is standard. The open alignment terms are the catch-up, clawback on interim promote, and pref compounding.
- **Fee-income alignment 🟡:** ≈$4.75M in acquisition and asset-management fees (equity basis) is earned regardless of outcome, and the acquisition fee is paid at close. Combined with an exit-dependent return, the GP is paid early and with certainty, while the LP is paid late and only if the exit lands.
- **Affiliate fees:** unknown. → `Q-FEE-02`

---

## 8. Questions for the GP

**Must-ask**

| ID | Question | Bad-answer signal (the dodge) | Flag |
|---|---|---|---|
| `Q-DS-01` | What share of projected LP IRR comes from in-place cash flow vs. the exit, and what's the IRR at a flat exit cap? | Won't decompose the IRR; "real estate always appreciates"; the IRR falls below the 8% pref at a 5.5% exit | `GEN-08`, `EQUITY-06` |
| `Q-EXIT-01` | Why is the exit cap below the going-in cap, and what's the IRR at an exit cap equal to or above going-in? | "Cap rates will compress" with no thesis; no sensitivity offered | `EQUITY-06` |
| `Q-DS-02` | Strip out leverage and cap-rate compression: what is the unlevered, in-place return? | Treats the levered IRR as the only figure; "leverage is just how the deal works" | `GEN-07` |
| `Q-DS-03` | What is the return under a bear case: flat rents, higher exit cap, no refinance? | Single-point pro forma; "we underwrite conservatively" with nothing to show; a bear case that is still a gain | `GEN-13`, `GEN-17` |
| `Q-RISK-02` | When does the rate cap expire relative to debt maturity, and what's the cost to extend it at current pricing? | Cap expires before maturity; extension cost not modeled; "rates should be lower by then" | `GEN-10` |
| `Q-RISK-01` | When does the debt mature relative to the 5-yr hold, and what's the refinance or extension plan? | Maturity falls inside the hold; "we'll refinance" with no terms; no plan if the refi market shuts | `GEN-09` |
| `Q-EXIT-02` | Does the business plan depend on a refinance, and what happens to distributions if the refi isn't available on the assumed terms? | Capital return requires a refi at lower rates; "the refi market will reopen" | `EQUITY-07` |
| `Q-RISK-03` | Can you provide T-12 actuals, the rent roll, and complete debt terms? | T-3/T-6 only; rent roll withheld; "confidential until you commit" | `GEN-12`, `GEN-15` |
| `Q-GP-02` | Can you restate the "30% IRR" as net-to-LP IRR on fully realized, exited deals only? | Offers only project-level or GP-level IRR; "most deals are still performing"; can't separate realized from marked | `GEN-05`, `GEN-14` |
| `Q-GP-01` | How much of your own capital is in this deal, on the same terms as LPs? | "Sweat equity is our investment"; co-invest is a fee waiver, not cash; a token amount on better terms | `GEN-01` |
| `Q-GP-03` | Have you or your principals faced any regulatory action, enforcement, or investor litigation? | "Nothing material"; blames the LP or regulator; a search surfaces something undisclosed | `GEN-02` |
| `Q-FEE-03` | Is the waterfall deal-by-deal or whole-of-fund, is there a clawback, and what is the catch-up? | Can't explain the catch-up; "you get paid when we get paid"; promote on interim or refi cash with no clawback | `EQUITY-01`, `EQUITY-02`, `EQUITY-03` |
| `Q-FEE-04` | Is the 8% pref cumulative, and does unpaid pref carry forward and compound? | Non-cumulative; simple-only; vague on carry-forward | `EQUITY-04`, `EQUITY-05` |
| `Q-FEE-01` | Can you provide the complete fee schedule, including each fee's basis, loan placement, refinance, construction management and admin, and the full waterfall? | "Standard market fees"; partial list; "the PPM has it" without producing it | `GEN-16` |
| `Q-FEE-02` | Which service providers are GP-affiliated, what do they charge, and are those rates third-party-benchmarked? | "All arm's-length" without naming providers; no benchmark | `GEN-06` |
| `Q-MKT-01` | What submarket supply pipeline and absorption data support the rent-increase assumption? | Metro or "Sun Belt" optimism standing in for submarket data; no supply pipeline acknowledged | `GEN-18` |
| `Q-DIST-01` | What is the projected distribution schedule, and at what milestones does LP capital start returning? | "We'll distribute when the deal supports it"; no milestones | `GEN-11` |
| `Q-LIQ-01` | What are my options if I need to exit before year 5? | "A secondary market may develop"; "we'll try to accommodate" | — |

**Nice-to-ask**

| ID | Question | Bad-answer signal | Flag |
|---|---|---|---|
| `Q-GP-04` | How have headcount and deal-monitoring capacity grown alongside AUM? | AUM multiplied with a flat team; no named asset manager | `GEN-04` |
| `Q-DIST-02` | When are capital calls expected, and what's the consequence of a missed call? | "Calls as needed"; punitive dilution buried in the docs | — |
| `Q-LIQ-02` | When will K-1s be delivered, and have they historically arrived before the filing deadline? | "As soon as we can"; a history of extensions | — |

---

## 9. Diligence Checklist

- **PPM and operating agreement:** confirm the waterfall, catch-up, clawback, pref terms (cumulative, compounding), every fee and its basis, and affiliate arrangements.
- **Loan term sheet or loan documents:** LTV/LTC, index and spread, maturity, extension options and their tests, required reserves, **rate cap strike, term and replacement-cost escrow**.
- **Rate-cap confirmation** from the cap provider, with expiry date vs. loan maturity.
- **Appraisal or broker opinion of value** supporting both the 5.5% entry and the 5.0% exit cap, plus sale comps.
- **Rent comps for renovated units** in the actual submarket, plus submarket supply-pipeline and absorption data.
- **T-12 and rent roll**, reconciled to bank statements or operating statements.
- **Sponsor background:** regulatory history (SEC, FINRA, state), litigation search on the sponsor and principals, and Form D filings for prior raises.
- **Track-record verification:** prior LP references and actual distribution statements for exited deals, to test the "30% IRR" against realized, net-to-LP cash.
- **Sensitivity model:** the sponsor's own model run at 5.5% and 6.0% exit caps and a higher-for-longer rate path.

---

## 10. Verdict

**Pursue with conditions.**

*Screening output only, not investment advice.*

**Reasoning.** The headline terms are within market norms: an 8% pref, a 20% promote, in-range fees and a 5-yr hold. On the sponsor's own numbers the return clears VNQ plus the 5-yr illiquidity hurdle comfortably, whether 16% is net or gross (≈11.4% net). Enough is disclosed to underwrite the core return story, and that story is the problem. ≈73% of profit lands at exit 🟡. The exit is priced at a cap 50bps below entry and below today's 10yr Treasury 🟢. The structure is levered with floating-rate bridge debt whose leverage, maturity and rate cap are all undisclosed. That is the financing-story cluster (`GEN-07` + `GEN-08` + `EQUITY-06`). It is resolvable with numbers the GP should already have, which is why this is a conditional pursue rather than a Pass. The residual absences (`GEN-15`, `GEN-11`, `GEN-13`, `GEN-17`) are conditions, not the verdict.

**Biggest swing factor:** the **exit cap**, together with the **bridge-debt terms**. Each 50bps of exit-cap expansion removes roughly 8–9% of sale value before leverage. If the rate cap expires or the loan matures before the planned sale, the LP faces a forced sale or refi in whatever market exists at that point.

**What would have to be true to commit:**
1. At a **flat 5.5% exit cap**, the GP's model still produces a **net-to-LP IRR of at least ~8–9%**. That means it clears the 8% pref and VNQ's 4.92% plus the 300–400bps 5-yr illiquidity hurdle (≈7.9–8.9%).
2. **Loan maturity plus extensions extends beyond the 5-yr hold**, the **rate cap covers through maturity** or its extension cost is budgeted, and the plan does not require a refinance to return capital.
3. The "30% IRR" is restated as **realized, net-to-LP, deal-by-deal** figures with losers included, and the prior *multifamily exits* support it.
4. The 16% / 2.0x is confirmed as **net to LP**, or a net figure is provided. Catch-up, clawback on any interim promote, cumulative pref and the full fee list (including loan placement and construction management) are disclosed and in range.
5. The GP has **meaningful cash co-investment on LP terms**, and there is a clean regulatory and litigation record.

If item 1 or item 2 fails, the verdict becomes **Pass**.

**Who it suits:** an LP who can lock up capital for 5 years with no secondary liquidity, who accepts that most of the return arrives at one sale event, and who sizes this as one position within diversified real-estate exposure rather than an income holding. It does not suit an LP who needs steady distributions, or one who would be forced to sell or meet a capital call if the 2022–24 rate-cap pattern repeats.
