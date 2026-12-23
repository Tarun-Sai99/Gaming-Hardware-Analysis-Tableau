# 🎮 Gaming Hardware Analysis (Tableau)

A Tableau project comparing **48 graphics cards** on price, speed and memory to answer one question: **which card gives the most performance for the money in December 2026?**

One interactive dashboard with four charts, three headline figures and filters for vendor, generation and memory size.

---

## 📌 Business Questions

1. Which cards deliver the most frames per second for their price?
2. What does each frame cost, and which cards are poor value?
3. How far have prices moved from the official launch price?
4. How well does each card hold up from 1080p to 4K?

---

## 📊 Dashboard

![Dashboard preview](images/dashboard_preview.png)

*Preview drawn in Python from the same data. Open [`Gaming_Hardware_Analysis.twbx`](Gaming_Hardware_Analysis.twbx) in Tableau for the interactive version.*

| Chart | What it answers |
|---|---|
| Price vs Performance (scatter) | Which cards sit above the crowd for their price |
| Cost per Frame (sorted bars) | Ranking by US dollars per frame at 1440p |
| Price over Time (lines) | New price as a percentage of launch price, by month |
| Performance by Resolution (heatmap) | Average frame rate at 1080p, 1440p and 4K |

Selecting a card in the scatter plot filters the other three charts to that card.

---

## 💡 Key Insights

Figures cover the 15 current-generation cards, at new US prices.

1. **Every card costs more than at launch.** The median is **67% above** the launch price.
2. **Intel's budget cards are the best value.** The Arc B580 costs **$6.49 per frame** at 1440p and the Arc B570 $6.52.
3. **The fastest card is the worst value.** The RTX 5090 is 30% faster than the RTX 5080 but costs 3.8 times as much, at **$43.04 per frame**.
4. **AMD matches NVIDIA for less in the upper mid-range.** The RX 9070 XT and RTX 5070 Ti are level at 1440p (116.5 and 116.8 FPS), and the AMD card is $290 cheaper.
5. **Extra memory is expensive.** The 16 GB RTX 5060 Ti costs $300 more than the 8 GB version for 7% more speed at 1440p.
6. **Prices climbed in the second half of 2026.** Across the 12 cards with a price in both months, the median went from 123% of launch price in July to 171% in December.

---

## 🗂️ Dataset

Collected on 23 December 2026 from public sources. Everything is in [`data/`](data), and [`data_dictionary.csv`](data/data_dictionary.csv) describes the original fields.

| File | Rows | Contents |
|---|---|---|
| `gpus.csv` | 48 | One row per graphics card: specs, prices, frame rates |
| `gpu_benchmarks.csv` | 288 | Frame rate by card, resolution and test type |
| `gpu_price_history.csv` | 1,937 | Monthly new and used prices |
| `cpus.csv`, `cpu_benchmarks.csv` | 41 / 107 | Processor data, not used in this dashboard yet |
| `price_observations.csv` | 68 | Individual retailer prices |
| `sources.csv` | 17 | Every source, its link and what it was used for |

Two fields were added for Tableau: `vram_tier` in the benchmark and price history files, and `fps_1440p_quality` in `gpus.csv`.

---

## 🧹 Data Preparation

| Issue found | How it was handled |
|---|---|
| New prices no longer exist for most older cards | Used prices for older cards, new prices for current ones, labelled in `value_price_basis` |
| Two benchmark results look wrong at the source (RX 6600 at 1440p, RX 7600 XT at 1080p) | Kept but flagged `Check`, and left out of the charts |
| 18 unusual monthly prices | Flagged `Check` and left out of the price chart |
| No reliable price for the RTX 4060 Ti 16GB | Left blank rather than estimated |
| Tables have different levels of detail | Kept as three data sources so rows are not duplicated |

Run the quality checks and reproduce the headline figures with:

```
pip install pandas
python scripts/check_data.py
```

---

## 🧮 Calculated Fields

| Field | Formula | Purpose |
|---|---|---|
| `Cost per Frame (USD)` | `IF [fps_1440p_quality] = "OK" THEN [value_price_usd] / [raster_fps_1440p] END` | The main value metric |
| `Price vs Launch` | `([value_price_usd] - [launch_msrp_usd]) / [launch_msrp_usd]` | Price change since launch |
| `Cards compared`, `Median price vs launch`, `Lowest cost per frame` | `COUNTD([gpu_id])`, `MEDIAN([Price vs Launch])`, `MIN([Cost per Frame (USD)])` | The three headline figures |
| `Has Cost?` | `NOT ISNULL([Cost per Frame (USD)])` | Leaves out cards without a usable value |
| `Card` | `REPLACE(REPLACE([gpu_name], "GeForce ", ""), "Radeon ", "")` | Short chart labels |
| `Show Row?` | Compares each row with the Vendor, Generation and Memory parameters | One set of controls for all three data sources |

---

## ⚠️ Limitations

- Prices are US only and change daily. The two Arc prices are from November 2026.
- Frame rates are averages across 11 games on one test PC, without ray tracing or upscaling.
- New and used prices are not directly comparable, so look at one generation at a time.
- The RX 9070 GRE has no price history, so it is missing from the price chart.

---

## 🛠️ Tools

- **Tableau:** calculated fields, parameters, dashboard actions
- **Python (pandas):** data preparation and quality checks

---

## 📁 Repository Structure

```
├── Gaming_Hardware_Analysis.twbx   # Tableau workbook with its data
├── data/                           # CSV files, sources and data dictionary
├── images/                         # Dashboard preview
├── scripts/
│   └── check_data.py               # Data checks and headline figures
└── README.md
```

---

## 🙏 Credits

Benchmarks: [Tom's Hardware](https://www.tomshardware.com/reviews/gpu-hierarchy,4388.html). Prices: [Best Value GPU](https://bestvaluegpu.com/), [PlanMyPC GPU Price Index](https://planmypc.com/gpu-prices) (December 23, 2026), [TechFuel HQ](https://techfuelhq.com/articles/gpu-hierarchy-2026/), [Datacenter Disk](https://datacenterdisk.com/cpu-price-tracker) and Newegg. Specifications: Wikipedia, under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). The data belongs to its publishers and is included here for a non-commercial portfolio project.
