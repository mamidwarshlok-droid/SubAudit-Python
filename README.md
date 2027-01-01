# SubAudit (Python)

Finds repeating payments in a bank statement or Gmail receipts, and shows where a family is wasting money.

## Run it

Needs Python 3.9 or newer. Nothing else to install.

    python3 app.py            demo with a made-up family
    python3 app.py --gmail    read your own Gmail (read-only)
    python3 evaluate.py       accuracy on simulated data
    python3 -m unittest -v    run the 10 tests

Screens: landing, choose data, scanning, usage check, result, quick wins, then a dashboard with 5 tabs.

Demo path: Check my family's leaks > Run leak check > tick Hotstar as Not used > Show my leaks > See how to fix it > Mark as fixed > Open my dashboard.

The website opens at http://localhost:8000. Press Ctrl+C to stop.

## Gmail setup

1. Turn on 2-Step Verification in your Google account.
2. Make an App Password at https://myaccount.google.com/apppasswords
3. Run `python3 app.py --gmail` and type it when asked. It is hidden and never saved.
4. Delete the App Password after the demo. Never put it in the code or on a slide.

If Mac shows a certificate error, run "Install Certificates.command" from the Python folder in Applications.

## How it works

    bank CSV / emails -> readers.py -> merchants.py -> detector.py -> auditor.py -> pages.py -> app.py

| File | Job |
|---|---|
| readers.py | Gets date, merchant and amount from a CSV, saved emails or Gmail |
| merchants.py | Turns "UPI-AUTOPAY/NETFLIX COM/99" into "Netflix" |
| detector.py | Checks if payments repeat at regular gaps for the same amount |
| auditor.py | Finds unused plans, family-plan savings and similar services |
| app.py | Runs the website and handles the buttons |
| pages.py | Builds each screen |
| evaluate.py | Measures precision and recall on simulated data |

Score = 0.5 x regularity of dates + 0.5 x stability of amounts. A score of 0.75 or more is a subscription.

## Limits

- Needs at least 3 monthly payments before it can detect one.
- Some bills with similar amounts each month can be wrongly detected.
- It cannot know if you USE a service. You mark that yourself.
- Family-plan prices in merchants.py are samples. Check them before presenting.
- Accuracy is measured on simulated data, not real bank data.
- Data is kept in memory and is gone when the program stops.

## Likely questions

**Why Python?** Email, CSV, dates, statistics and a web server are all built in.

**Is this machine learning?** No. It uses rules and a score, so every result can be explained. Machine learning is future work and needs labelled bank data.

**Why the median and not the average?** One missed month changes the average a lot, but hardly changes the median.

**What if the bank and Gmail show the same payment?** Same member, merchant and amount within 3 days is counted once.

**Is Gmail safe?** The mailbox is opened read-only, the password is not saved, and the data stays on this computer.

**What is precision and recall?** Precision: of those we called subscriptions, how many really were. Recall: of the real ones, how many we found.

## Papers

1. Einav, Klopack, Mahoney (2025). Selling Subscriptions. American Economic Review 115(5), 1650-71. https://doi.org/10.1257/aer.20231612
2. Mathur et al. (2019). Dark Patterns at Scale. Proc. ACM HCI 3, CSCW, Article 81. https://doi.org/10.1145/3359183
3. Sheng et al. Anatomy of a Privacy-Safe Large-Scale Information Extraction System Over Email. Google Research. https://research.google/pubs/anatomy-of-a-privacy-safe-large-scale-information-extraction-system-over-email/
4. Kok, Yih (2009). Extracting Product Information from Email Receipts using Markov Logic. CEAS. https://alchemy.cs.washington.edu/papers/kok09b
5. Yousfi (2019-2020). Detection of recurring behavior in banking data. Master's thesis. https://backend.mhpc.sissa.it/sites/default/files/2023-09/Yousfi_Tesi.pdf

Rule: RBI, Digital Payments - E-mandate Framework, 2026 (21 April 2026). https://www.rbi.org.in/Scripts/NotificationUser.aspx?Id=13374
