# DietCode STM: Demo Runbook

This guide provides the exact steps required to demonstrate the DietCode STM system safely and reliably.

## Prerequisites
- Windows environment
- Node.js (for frontend)
- Python 3.12 (for backend)

## 1. Start DietCode
Open a PowerShell terminal in the `scripts` directory and run:
```powershell
.\start_demo.ps1
```
This will launch the backend and frontend in separate windows. 
Wait until Vite outputs a `http://localhost:5173/` URL, then open it in your browser.

## 2. Confirm DEMO Mode
In the browser, look at the **DATA SOURCE** panel on the left.
- Verify the **MODE** is `DEMO`.
- Verify the **STATUS** is `READY`.
- (Optional) Confirm the Live Refresh button is disabled.

## 3. Confirm System Health
Look at the **SYSTEM VALIDATION** panel.
- Ensure all modules (Physics Engine, Spark Pipeline, PyTorch ML, TensorFlow ML, Monte Carlo, Optimizer) read **READY** in green.
- Ensure all scientific checks read **PASS**.

## 4. Start Assessment
- Click **START NEW ASSESSMENT** in the **OPERATIONAL ACTIONS** panel.
- The pipeline will spin up. Wait roughly 10 seconds for the backend to return an assessment.
- You will be automatically redirected to the **Active Conjunction** page.

## 5. Show Orbital Data
Point out the **ASSESSMENT ID** and the **OBJECTS** involved in the conjunction at the top of the page. Explain that this was generated from the DEMO synthetic data.

## 6. Show Spark Filtering
(Explain verbally) The system uses an Apache Spark backend to parse the catalog and reduce thousands of possible combinations down to the single candidate pair currently displayed.

## 7. Show Conjunction
Point to the **PHYSICAL CONJUNCTION ANALYSIS** panel.

## 8. Show Physical Metrics
Highlight the **TIME OF CLOSEST APPROACH (TCA)**, **MISS DISTANCE**, and **RELATIVE VELOCITY**. Note that this is calculated via deterministic SGP4 propagation (the source of truth).

## 9. Show ML Assessment
Direct attention to the **MODEL ASSESSMENT (DECISION SUPPORT)** panel.
- Explain the TensorFlow risk classification (e.g., HIGH).
- Emphasize that these models act as decision support only, and do not override physical reality.

## 10. Show Uncertainty
Scroll down to the **MONTE CARLO UNCERTAINTY ESTIMATE**.
- Show the 100-sample baseline table.
- Explain the median miss and the P01 (worst case) metrics.

## 11. Show Maneuver Candidates
Point out the **SIMULATED MANEUVERS** table.
- Explain how different $\Delta V$ magnitudes yield different expected safety improvements (P05).

## 12. Show Recommendation
Look at the **SYSTEM RECOMMENDATION vs OPERATOR DECISION** panel.
- State which maneuver the optimizer selected and point out the configured safety boundary reasoning.

## 13. Approve
- As the operator, click the **APPROVE** button.

## 14. Show Simulated Command
- A **SIMULATED COMMAND PACKAGE** terminal block will appear at the bottom of the screen.

## 15. Confirm NO FLIGHT UPLINK
- Read the warning label aloud: **WARNING: SIMULATION ONLY. NO FLIGHT UPLINK GENERATED.**
- Emphasize that approval guarantees safe evaluation without real-world risk.

## 16. Run a Second Assessment
- Click the top navigation to return to the **Dashboard Overview**.
- Click **START NEW ASSESSMENT** again.

## 17. Reject the Recommendation
- Once the new conjunction appears, review the recommendation.
- Click **REJECT** instead of Approve.

## 18. Confirm No Command Package
- Note that the operator decision marks as `REJECTED` and no command package is generated.

## Troubleshooting
- **BACKEND UNAVAILABLE**: Ensure `uvicorn` hasn't crashed. Run `.\start_backend.ps1` manually to check for errors.
- **DATA SOURCE UNAVAILABLE**: Ensure you have not explicitly set `ORBITAL_DATA_MODE=live` without providing Space-Track credentials in `.env`.
- To clear the dashboard state for a fresh presentation, use the **RESET DEMO STATE** button on the overview page.
