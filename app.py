import streamlit as st
import os
import time
from google import genai
# Import your modules directly from the internal package directory
from src.agents import TransactionParser, SubscriptionAuditAgent, NegotiationAgent

st.set_page_config(page_title="NestEgg Concierge", page_icon="🥚", layout="wide")

st.title("NestEgg 🥚")
st.subheader("Hyper-Secure Micro-Budgeting & Vendor Negotiator")

# Ensure API Key check
api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    st.warning("⚠️ GEMINI_API_KEY environment variable not detected. Please check your system environment.")

# Text block simulation input
sample_statement = """06/01/2026 CARD ENDING 1234 NETFLIX.COM PREMIUM MALMÖ -22.99
06/05/2026 ACH WITHDRAWAL COMCAST CABLE WIRELESS -115.00"""

raw_text = st.text_area("Paste Raw Bank Statement Log for Local Sandboxing:", value=sample_statement, height=150)

if st.button("Run Financial Defense Pipeline") and api_key:
    with st.spinner("Processing..."):
        
        # Phase 1: Sandbox Local Layer
        st.markdown("### 🔒 Phase 1: Local Data Sandboxing")
        sanitized_candidates = TransactionParser.extract_recurring_candidates(raw_text)
        st.success("PII stripped locally. Structural expenditure maps safely serialized.")
        
        # Connect to client framework safely using context manager
        with genai.Client() as client:
            # Phase 2: Audit Agent
            st.markdown("### 🔍 Phase 2: Subscription Audit Agent")
            audit_agent = SubscriptionAuditAgent(client)
            audit_results = audit_agent.audit_transactions(sanitized_candidates)
            
            st.metric(label="Tracked Monthly Subscriptions Drain", value=f"${audit_results.total_monthly_drain:.2f}")
            
            # Phase 3: Negotiation Generator Engine
            st.markdown("### ⚡ Phase 3: Negotiation Agent Engine")
            negotiation_agent = NegotiationAgent(client)
            
            for sub in audit_results.subscriptions:
                if sub.is_negotiable:
                    time.sleep(1) # Intentional API rate padding
                    strategy = negotiation_agent.generate_negotiation_strategies(sub)
                    
                    with st.expander(f"Leverage Arsenal for: {sub.vendor} (${sub.monthly_cost})"):
                        st.write(f"**Competitors Found:** {', '.join(sub.competitor_alternatives)}")
                        st.markdown("**Polite Loyalty Opener:**")
                        st.info(strategy.script_variant_polite)
                        st.markdown("**Aggressive Retention Opener:**")
                        st.warning(strategy.script_variant_aggressive)
                        st.markdown("**Formal Termination Contract Letter:**")
                        st.code(strategy.formal_cancellation_letter, language="text")