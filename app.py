import streamlit as st
from agent import answer_question
from pdf_export import create_pdf_report

st.title("💼 CFO Copilot")
st.write("Ask me questions about your financial data!")

question = st.text_input("Your question:", placeholder="What was June 2025 revenue vs budget?")

if st.button("Ask") or question:
    if question:
        with st.spinner("Analyzing..."):
            answer = answer_question(question)
            
            if isinstance(answer, dict):
                st.write(answer["text"])
                if "chart" in answer and answer["chart"] is not None:
                    st.plotly_chart(answer["chart"], use_container_width=True)
            else:
                st.write(answer)
    else:
        st.warning("Please enter a question!")

# PDF Export Section
st.divider()
st.subheader("📄 Export PDF Report")

export_month = st.text_input("Enter month for report (YYYY-MM):", placeholder="2025-06")

if st.button("Generate PDF Report"):
    if export_month:
        try:
            with st.spinner("Generating PDF..."):
                pdf_buffer = create_pdf_report(export_month)
                
                st.download_button(
                    label="Download PDF Report",
                    data=pdf_buffer,
                    file_name=f"CFO_Report_{export_month}.pdf",
                    mime="application/pdf"
                )
                st.success(f"PDF report generated for {export_month}!")
        except Exception as e:
            st.error(f"Error generating PDF: {str(e)}")
    else:
        st.warning("Please enter a month in YYYY-MM format")

st.sidebar.header("📊 Example Questions")
st.sidebar.markdown("**Revenue & Budget:**")
st.sidebar.write("- What was revenue in June 2025?")
st.sidebar.write("- Show me June 2025 revenue vs budget")

st.sidebar.markdown("**Profitability:**")
st.sidebar.write("- What's the gross margin for June 2025?")
st.sidebar.write("- Show me EBITDA for 2025-06")

st.sidebar.markdown("**Expenses & Cash:**")
st.sidebar.write("- Break down Opex for June 2025")
st.sidebar.write("- What's the cash runway for June 2025?")