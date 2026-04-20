import pandas as pd
import streamlit as st

st.set_page_config(page_title="Compliance Control Dashboard", layout="wide")

CONTROL_NAME = "Physical Address Control"
CONTROL_DESC = (
    "A record is compliant if it contains a complete and usable physical address. "
    "Missing values, placeholder values, PO Boxes, and clearly incomplete entries "
    "are treated as non-compliant."
)

PLACEHOLDERS = {"unknown", "n/a", "na", "null", "none", "remote", "tbd"}

def check_address_quality(address):
    # Simple validation logic to flag invalid or incomplete addresses.
    # This checks adress structure and completeness, not real-world address existence.
    if pd.isna(address):
        return "invalid", "Missing address"

    address = str(address).strip()
    if address == "":
        return "invalid", "Blank address"

    address_lower = address.lower()

    if address_lower in PLACEHOLDERS:
        return "invalid", "Address is a placeholder value"

    if "po box" in address_lower or "p.o. box" in address_lower:
        return "invalid", "PO Box instead of physical address"

    tokens = address.split()
    if len(tokens) < 3:
        return "invalid", "Incomplete address"

    has_digit = any(ch.isdigit() for ch in address)
    if not has_digit:
        return "invalid", "No street number detected"

    return "valid", ""

df = pd.read_csv("data.csv")

df[["status", "failure_reason"]] = df["physical_address"].apply(
    lambda x: pd.Series(check_address_quality(x))
)

total_records = len(df)
passed_count = (df["status"] == "valid").sum()
failed_count = (df["status"] == "invalid").sum()
compliance_rate = round((passed_count / total_records) * 100, 1) if total_records else 0.0

failed_df = df[df["status"] == "invalid"].copy()


st.title("Compliance Control Dashboard")
st.subheader(CONTROL_NAME)
st.write(CONTROL_DESC)

st.info(
    "This control validates address structure and completeness only. "
    "It does not verify whether an address exists in the real world."
)

col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Records", total_records)
col2.metric("Compliant", passed_count)
col3.metric("Non-Compliant", failed_count)
col4.metric("Compliance Rate", f"{compliance_rate}%")

st.markdown("### Failed Records")
st.dataframe(
    failed_df[["record_id", "customer_name", "physical_address", "failure_reason"]],
    use_container_width=False
)

# Uncomment next 2 lines to show entire data
#st.markdown("### Full Dataset")
#st.dataframe(df, use_container_width=True)