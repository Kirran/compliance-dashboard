import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

# 1. SETUP - Wide mode is essential
st.set_page_config(layout="wide")

st.title("🛡️ Systems Assurance: Physical Address Control")

# 2. LOAD DATA
df = pd.read_csv("audit_results.csv")
effectiveness = (len(df[df['classification']=='Compliant'])/len(df)) * 100
compliant = len(df[df['classification']=='Compliant'])
non_compliant = len(df[df['classification']=='Non-Compliant'])
ambiguous = len(df[df['classification']=='Ambiguous'])
total = len(df)

effectiveness = (compliant / total) * 100

# 3. METRICS - Keep them on one line
c1, c2, c3, c4 = st.columns(4)
c1.metric("Total Audited", total)
c2.metric("Compliance Rate", f"{effectiveness:.1f}%")
c3.metric("Non-Compliant", non_compliant)
c4.metric("Ambiguous", ambiguous)
exception_rate = ((len(df[df['classification']=='Non-Compliant']) + 
                   len(df[df['classification']=='Ambiguous'])) / len(df)) * 100

st.divider()

# 4. THE CORE LAYOUT - Split 50/50 with tighter constraints
col_chart, col_summary = st.columns([1.5, 1])


with col_chart:
    st.write("### Compliance Breakdown")
    fig, ax = plt.subplots(figsize=(6, 4), facecolor="none")
    ax.set_facecolor("none")
    # 1. Get the data
    counts = df['classification'].value_counts()

    # 2. Define a strict color map
    # This ensures "Compliant" is ALWAYS green and "Non-Compliant" is ALWAYS red
    color_map = {
    'Compliant': '#2ecc71', # Emerald Green
    'Non-Compliant': '#e74c3c', # Alizarin Red
    'Ambiguous': '#f1c40f' # Sunflower Yellow
    }

    # 3. Apply the colors based on the order of the 'counts' index
    colors = [color_map.get(label, '#808080') for label in counts.index]

    ax.pie(counts, labels=counts.index, autopct='%1.1f%%',
    colors=colors,
    textprops={'fontsize': 9, 'fontweight': 'bold'})

    plt.tight_layout()
    # use_container_width=False prevents it from blowing up
    st.pyplot(fig, use_container_width=False)

with col_summary:
    st.write("### Executive Audit Verdict")
    

    # Logic to switch the "Look" based on compliance
    if effectiveness < 50:
        # This creates the RED box with the "Alert" font
        st.error("🚨 **Control Status: High Risk / Not Operating Effectively**")
        verdict_msg = "The control is not operating effectively due to a high exception rate."
    elif effectiveness < 80:
        # This creates a YELLOW box
        st.warning("⚠️ **CAUTION: Suboptimal Control**")
        verdict_msg = "The control is functioning but requires **Immediate Improvement**."
    else:   
        # This creates the GREEN box
        st.success("✅ **PASS: Effective Control**")
        verdict_msg = "The control environment is **Satisfactory**."

    # Detailed Findings below the colored box
    st.markdown(f"""
    **{verdict_msg}**

    * **Exception Rate:** {exception_rate:.1f}%
    * **Key Issues:** PO Boxes, placeholder values (N/A/Unknown), and vague or non-physical address.
    * **Impact:** KYC gaps, regulatory non-compliance, and potential service delivery failures due to unusable address data.

    **Recommendation:** Implement automated physical address verification at the data-entry stage.
    """)


# 5. THE TABLE - Force it to be visible
st.write("### 🔍 Audit Trail")
# Height of 300+ is the "sweet spot" to keep see more of table content on one page
st.dataframe(df, use_container_width=True, height=350)
