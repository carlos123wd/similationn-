import streamlit as st
import pandas as pd

# --- FIX 1: Layout Configuration and Title ---
st.set_page_config(
    page_title="Restaurant Financial Simulator",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- FIX 2 & 3: Final CSS Polish (Reduced Top Spacing & Content Width) ---
st.markdown("""
    <style>
        /* 1. Reduce Top Padding (Fixing the Big Space Issue) */
        .block-container {
            padding-top: 1rem; /* Highly reduced top space */
            padding-bottom: 3rem;
        }
        
        /* 2. Control Content Width (Making lines less wide and more elegant) */
        .st-emotion-cache-maxv3y {
            max-width: 1000px; /* Limits the content width to a maximum of 1000px */
            padding: 1rem;
        }

        /* 3. General Cleanup and Font Smoothing */
        body {
            -webkit-font-smoothing: antialiased;
            -moz-osx-font-smoothing: grayscale;
        }

    </style>
    """, unsafe_allow_html=True)
# --- END FIXES ---


# --- Core Calculation Functions ---
def calculate_ideal_price(cost_dish, tax_rate, app_rate, fixed_cost_rate, desired_profit):
    total_expenses = tax_rate + app_rate + fixed_cost_rate + desired_profit
    if total_expenses >= 1.0:
        return 0, 0
    margin_denominator = 1.0 - total_expenses
    selling_price = cost_dish / margin_denominator
    cmv_percent = (cost_dish / selling_price) * 100 if selling_price > 0 else 0
    return selling_price, cmv_percent

def simulate_promotion(original_price, discount_percent):
    price_after_discount = original_price * (1 - discount_percent)
    discount_value = original_price * discount_percent
    return price_after_discount, discount_value

# --- Streamlit UI Setup ---

st.title("Restaurant Financial Simulator")
st.markdown("---")

# --- 🎯 Sidebar: All Input Data ---

st.sidebar.header("🎯 1. Input Data (Cost Structure)")

# Input Values
dish_cost = st.sidebar.number_input("Dish Cost (CMV, R$):", min_value=1.0, value=15.0, step=1.0)
current_price = st.sidebar.number_input("Current Selling Price (R$):", min_value=1.0, value=35.0, step=1.0)
st.sidebar.markdown("---")
st.sidebar.header("⚖️ 2. Rate Configuration (%)")

# Rate Sliders (In English)
tax_rate = st.sidebar.slider("Tax Rate (Simples Nacional):", 0.04, 0.15, 0.08, 0.01)
app_rate = st.sidebar.slider("iFood/App Commission Rate:", 0.0, 0.30, 0.23, 0.01)
fixed_cost_rate = st.sidebar.slider("Fixed Cost Rate (Overhead):", 0.15, 0.35, 0.25, 0.01)
desired_profit = st.sidebar.slider("Desired Net Profit Rate:", 0.05, 0.25, 0.15, 0.01)

# Display Summary
total_required_rate = (tax_rate + app_rate + fixed_cost_rate + desired_profit) * 100
st.sidebar.info(f"Total Cost/Profit Rate: {total_required_rate:.1f}%")

# --- 📊 Main Dashboard Area ---

col1, col2 = st.columns(2)

# --- Section 1: Pricing Analysis ---

with col1:
    st.header("1. Pricing Analysis & Ideal CMV")
    
    ideal_price, ideal_cmv = calculate_ideal_price(dish_cost, tax_rate, app_rate, fixed_cost_rate, desired_profit)
    
    # Calculate current CMV and Profit based on the CURRENT price
    current_cmv = (dish_cost / current_price) * 100 if current_price > 0 else 0
    
    st.subheader("Current Performance")
    
    st.metric(label="Current Selling Price (R$)", value=f"R$ {current_price:.2f}")
    st.metric(label="Current CMV (%)", value=f"{current_cmv:.1f}%", delta_color="inverse")
    
    if current_cmv > 35:
        st.error("🚨 Warning: Current CMV is too high for the Brazilian standard (Target: 25-35%).")
    elif current_cmv < 25:
         st.success("✅ Excellent CMV!")
    
    st.markdown("---")
    
    st.subheader("Ideal Pricing Recommendation")
    
    if ideal_price > 0:
        st.success(f"**Ideal Selling Price (R$):** R$ {ideal_price:.2f}")
        st.info(f"**Target CMV at Ideal Price (%):** {ideal_cmv:.1f}%")

        # Price Breakdown Table (English)
        st.markdown("#### Price Breakdown Table")
        data = {
            'Component': [
                'Actual Cost (CMV)', 
                'Tax (Impostos)', 
                'App Commission', 
                'Fixed Costs', 
                'Net Profit (Desired)'
            ],
            'Value (R$)': [
                dish_cost,
                ideal_price * tax_rate,
                ideal_price * app_rate,
                ideal_price * fixed_cost_rate,
                ideal_price * desired_profit
            ],
            'Rate (%)': [
                ideal_cmv,
                tax_rate * 100,
                app_rate * 100,
                fixed_cost_rate * 100,
                desired_profit * 100
            ]
        }
        df = pd.DataFrame(data)
        df.columns = ['Component', 'Value (R$)', 'Rate (%)']
        st.dataframe(df.set_index('Component'), use_container_width=True)
        
    else:
        st.error("Cannot calculate ideal price. Total required rate exceeds 100%.")

# --- Section 2: Promotion Simulator ---

with col2:
    st.header("2. Promotion Simulator (Coupon Analysis)")
    
    st.markdown(f"**Simulating against Current Price:** R$ {current_price:.2f}")
    
    discount_rate = st.slider("Coupon Discount Percentage (%)", 0.0, 0.50, 0.20, 0.01)
    
    price_after_discount, discount_value = simulate_promotion(current_price, discount_rate)
    
    total_rates = tax_rate + app_rate + fixed_cost_rate 
    new_net_profit_value = (price_after_discount * (1 - total_rates)) - dish_cost 
    
    new_cmv_percent = (dish_cost / price_after_discount) * 100 if price_after_discount > 0 else 0

    st.markdown("### Coupon Impact Metrics")
    
    st.metric(label="Selling Price After Coupon (R$)", value=f"R$ {price_after_discount:.2f}", delta=f"-R$ {discount_value:.2f}")
    st.metric(label="New CMV Percentage (%)", value=f"{new_cmv_percent:.1f}%", delta_color="inverse")
    st.metric(label="New Net Profit Value (R$)", value=f"R$ {new_net_profit_value:.2f}", delta_color="off")

    st.markdown("---")
    
    # Break-even Volume Increase Analysis (English)
    st.subheader("Break-even Volume Increase")
    
    try:
        original_net_profit_per_unit = (current_price * (1 - total_rates)) - dish_cost
        
        loss_per_unit = original_net_profit_per_unit - new_net_profit_value
        
        if new_net_profit_value > 0 and original_net_profit_per_unit > 0:
            volume_increase_needed = loss_per_unit / new_net_profit_value 
            
            st.warning("🚨 ALERT: Sales Volume Requirement")
            st.markdown(f"""
                To cover the profit loss from the **{(discount_rate * 100):.0f}%** coupon, 
                you must increase your sales volume by: **{(volume_increase_needed * 100):.0f}%**
            """)

        elif new_net_profit_value <= 0:
            st.error("🚫 Risk Alert: This promotion causes a Net Loss per unit (Prejuízo). Do not run this offer.")
        else:
             st.info("Initial profit is not positive.")

    except ZeroDivisionError:
        st.error("Cannot calculate break-even point. Check if the initial net profit is zero or negative.")
