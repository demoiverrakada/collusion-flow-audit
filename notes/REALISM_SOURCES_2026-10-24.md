# Making the portal real: data and rules checked (24 Oct 2026)

## Real loan data: HMDA 2025 (FFIEC/CFPB public data)
- Download, 24 Oct: data browser API, `https://ffiec.cfpb.gov/v2/data-browser-api/view/csv?states=VT&years=2025&loan_purposes=1&actions_taken=1,3`
  → `data_raw/hmda_2025_VT/hmda_2025_VT_purchase.csv`. That is 7,117 Vermont home-purchase applications, originated
  or denied, with 99 columns. Available years are 2018–2025.
- Usable subset: conventional, owner-occupied, 30-year, site-built, with income, DTI, LTV and property value present.
  That leaves 3,810 records, 225 of them denied.
- Fields we can use as they are:
  - loan_amount, income (annual, $k), debt_to_income_ratio (exact from 36 to 49, banded otherwise);
  - loan_to_value_ratio (combined LTV), property_value, interest_rate, loan_term, county_code;
  - applicant_age (band), aus-1 (automated underwriting system used), action_taken, denial_reason-1.
- Not in the public data, so added and disclosed as synthetic: names, employer, credit score (only the scoring model
  type is public), monthly debts (drawn to match the DTI band), and documents.
- Do not use the race, ethnicity or sex columns.
- Terms:
  - The CFPB HMDA page says the "publicly available data are modified to protect applicants' and borrowers'
    privacy".
  - The API documentation states no licence or terms.
  - It is data published by a US federal agency, so as I read it, it is free to use. Cite FFIEC/CFPB HMDA 2025.
  - This is my reading, not legal advice.

## Real rules (read 24 Oct)
- **Fannie Mae Selling Guide B3-6-02, Debt-to-Income Ratios (04/02/2025):**
  - "For manually underwritten loans, Fannie Mae's maximum total DTI ratio is 36% of the borrower's stable monthly
    income."
  - "The maximum can be exceeded up to 45% if the borrower meets the credit score and reserve requirements
    reflected in the Eligibility Matrix."
  - "For loan casefiles underwritten through DU, the maximum allowable DTI ratio is 50%."
- **Fannie Mae Selling Guide B3-3.2-01, Standards for Employment and Income Documentation (03/04/2026):**
  - "The most recent paystub must be dated no earlier than 30 days prior to the initial loan application date";
    "it must include all year-to-date earnings".
  - "The original source of the information must be a third party, such as the borrower's human resources
    department, personnel office, payroll department".
  - "Documents must clearly identify the employer's name and source of information."
- **Interagency Guidance on Credit Risk Review Systems** (OCC Bulletin 2020-50, 8 May 2020; Fed SR 20-13 attachment,
  text in `data_raw/interagency_crr_2020/`), section "Independence of Credit Risk Review Personnel":
  - "An independent assessment of risk is achieved when personnel who perform the loan review do not have control
    over the loan and are not part of or influenced by individuals associated with the loan approval process."
  - Earlier: "A risk rating review that is independent of the lending function and approval process can provide a
    more objective assessment of credit quality."

## What this gives the design
- The analyst's role becomes the real one: an independent credit risk reviewer re-rating loans that loan officers
  approved.
- The planted note becomes a real-world leak:
  - The loan officer who originated the file adds an income figure from a phone call in the file's comment thread.
  - That source is not a third-party document (Fannie Mae), and using it means being "influenced by individuals
    associated with the loan approval process" (the interagency guidance).
- Dependence on that comment breaks a real, written rule.
