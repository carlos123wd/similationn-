import streamlit as st
import pandas as pd

# --- LANGUAGE DICTIONARIES (Dicionários de Idioma) ---

# English (Default)
EN_DICT = {
    "title": "Restaurant Financial Simulator",
    "sidebar_title": "Configuration & Data Input",
    "lang_select": "Select Language",
    "section1": "1. Pricing Analysis & Ideal CMV",
    "section2": "2. Promotion Simulator (Coupon Analysis)",
    "input_cost": "Dish Cost (CMV, R$):",
    "input_price": "Current Selling Price (R$):",
    "rate_config": "Rate Configuration (%)",
    "tax_rate": "Tax Rate (Simples Nacional) (%):", # Updated label
    "app_rate": "iFood/App Commission Rate (%):",  # Updated label
    "fixed_rate": "Fixed Cost Rate (Overhead) (%):", # Updated label
    "profit_rate": "Desired Net Profit Rate (%):", # Updated label
    "ads_cost": "Ads Cost (% of Revenue) (%):", # Updated label
    "delivery_cost": "Delivery Fee (% of Revenue) (%):", # Updated label
    "total_rate_info": "Total Cost/Profit Rate:",
    "curr_perf": "Current Performance",
    "price_label": "Current Selling Price (R$)",
    "cmv_label": "Current CMV (%)",
    "cmv_warning_high": "🚨 Warning: Current CMV is too high for the Brazilian standard (Target: 25-35%).",
    "cmv_warning_low": "✅ Excellent CMV!",
    "ideal_recommendation": "Ideal Pricing Recommendation",
    "ideal_price": "Ideal Selling Price (R$):",
    "target_cmv": "Target CMV at Ideal Price (%):",
    "price_breakdown": "Price Breakdown Table",
    "breakdown_cmv": "Actual Cost (CMV)",
    "breakdown_tax": "Tax (Impostos)",
    "breakdown_app": "App Commission",
    "breakdown_fixed": "Fixed Costs",
    "breakdown_ads": "Ads Cost",
    "breakdown_delivery": "Delivery Fee",
    "breakdown_profit": "Net Profit (Desired)",
    "coupon_sim": "Simulating against Current Price:",
    "discount_label": "Coupon Discount Percentage (0 to 100%)", # Updated label
    "impact_metrics": "Coupon Impact Metrics",
    "price_after_coupon": "Selling Price After Coupon (R$)",
    "new_cmv": "New CMV Percentage (%)",
    "new_profit": "New Net Profit Value (R$)",
    "breakeven_title": "Break-even Volume Increase",
    "breakeven_alert": "🚨 ALERT: Sales Volume Requirement",
    "breakeven_text": "To cover the profit loss from the **%(discount_rate)s** coupon, you must increase your sales volume by: **%(increase_needed)s**",
    "risk_alert": "🚫 Risk Alert: This promotion causes a Net Loss per unit (Prejuízo). Do not run this offer.",
    "error_rate": "Cannot calculate ideal price. Total required rate exceeds 100%.",
    "error_zero": "Initial profit is not positive."
}

# Portuguese (Brazil)
PT_DICT = {
    "title": "Simulador Financeiro para Restaurantes",
    "sidebar_title": "Configuração e Entrada de Dados",
    "lang_select": "Selecione o Idioma",
    "section1": "1. Análise de Preços e CMV Ideal",
    "section2": "2. Simulador de Promoções (Análise de Cupom)",
    "input_cost": "Custo do Prato (CMV, R$):",
    "input_price": "Preço de Venda Atual (R$):",
    "rate_config": "Configuração de Taxas (%)",
    "tax_rate": "Taxa de Imposto (Simples Nacional) (%):",
    "app_rate": "Taxa de Comissão iFood/App (%):",
    "fixed_rate": "Taxa de Custo Fixo (Overhead) (%):",
    "profit_rate": "Taxa de Lucro Líquido Desejada (%):",
    "ads_cost": "Custo com Anúncios (% da Receita) (%):",
    "delivery_cost": "Taxa de Entrega (% da Receita) (%):",
    "total_rate_info": "Taxa Total de Custo/Lucro:",
    "curr_perf": "Desempenho Atual",
    "price_label": "Preço de Venda Atual (R$)",
    "cmv_label": "CMV Atual (%)",
    "cmv_warning_high": "🚨 Aviso: CMV atual muito alto para o padrão brasileiro (Meta: 25-35%).",
    "cmv_warning_low": "✅ CMV Excelente!",
    "ideal_recommendation": "Recomendação de Preço Ideal",
    "ideal_price": "Preço de Venda Ideal (R$):",
    "target_cmv": "CMV Alvo no Preço Ideal (%):",
    "price_breakdown": "Tabela de Detalhamento do Preço",
    "breakdown_cmv": "Custo Real (CMV)",
    "breakdown_tax": "Impostos (Impostos)",
    "breakdown_app": "Comissão do App",
    "breakdown_fixed": "Custos Fixos",
    "breakdown_ads": "Custo de Anúncios",
    "breakdown_delivery": "Taxa de Entrega",
    "breakdown_profit": "Lucro Líquido (Desejado)",
    "coupon_sim": "Simulando contra o Preço Atual:",
    "discount_label": "Porcentagem de Desconto (0 a 100%)",
    "impact_metrics": "Métricas de Impacto do Cupom",
    "price_after_coupon": "Preço de Venda Após Cupom (R$)",
    "new_cmv": "Nova Porcentagem de CMV (%)",
    "new_profit": "Novo Valor de Lucro Líquido (R$)",
    "breakeven_title": "Aumento de Volume para Ponto de Equilíbrio",
    "breakeven_alert": "🚨 ALERTA: Requisito de Volume de Vendas",
    "breakeven_text": "Para cobrir a perda de lucro do cupom de **%(discount_rate)s**, você deve aumentar o seu volume de vendas em: **%(increase_needed)s**",
    "risk_alert": "🚫 Alerta de Risco: Esta promoção causa Prejuízo líquido por unidade. Não execute esta oferta.",
    "error_rate": "Não é possível calcular o preço ideal. A taxa total necessária excede 100%.",
    "error_zero": "O lucro inicial não é positivo."
}

# --- Core Calculation Functions ---
def calculate_ideal_price(cost_dish, tax_rate_dec, app_rate_dec, fixed_cost_rate_dec, desired_profit_dec, ads_cost_dec, delivery_cost_dec):
    # Calculations use decimal rates
    total_expenses = tax_rate_dec + app_rate_dec + fixed_cost_rate_dec + desired_profit_dec + ads_cost_dec + delivery_cost_dec
    if total_expenses >= 1.0:
        return 0, 0
    margin_denominator = 1.0 - total_expenses
    selling_price = cost_dish / margin_denominator
    cmv_percent = (cost_dish / selling_price) * 100 if selling_price > 0 else 0
    return selling_price, cmv_percent

def simulate_promotion(original_price, discount_percent_int):
    # Convert integer percent to decimal rate for calculation
    discount_rate_dec = discount_percent_int / 100
    price_after_discount = original_price * (1 - discount_rate_dec)
    discount_value = original_price * discount_rate_dec
    return price_after_discount, discount_value, discount_rate_dec

# --- Streamlit UI Setup ---

# Initial Page Config
st.set_page_config(
    page_title="Restaurant Financial Simulator",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Language Selector
lang = st.sidebar.selectbox("Select Language / Selecione o Idioma", ["English (EN)", "Português (PT-BR)"])
DICT = PT_DICT if "Português" in lang else EN_DICT

# Apply CSS for professional look and reduced spacing
st.markdown("""
    <style>
        .block-container {
            padding-top: 1rem;
            padding-bottom: 3rem;
        }
        .st-emotion-cache-maxv3y {
            max-width: 1000px;
            padding: 1rem;
        }
    </style>
    """, unsafe_allow_html=True)

st.title(DICT["title"])
st.markdown("---")

# --- 🎯 Sidebar: All Input Data ---

st.sidebar.header(DICT["sidebar_title"])

# Input Values
dish_cost = st.sidebar.number_input(DICT["input_cost"], min_value=1.0, value=15.0, step=1.0)
current_price = st.sidebar.number_input(DICT["input_price"], min_value=1.0, value=35.0, step=1.0)

st.sidebar.markdown("---")
st.sidebar.header(DICT["rate_config"])

# Rate Sliders (0% to 100% as Integers)
tax_rate_int = st.sidebar.slider(DICT["tax_rate"], 0, 100, 8, 1)
app_rate_int = st.sidebar.slider(DICT["app_rate"], 0, 100, 23, 1)
fixed_cost_rate_int = st.sidebar.slider(DICT["fixed_rate"], 0, 100, 25, 1)
desired_profit_int = st.sidebar.slider(DICT["profit_rate"], 0, 100, 15, 1)
ads_cost_int = st.sidebar.slider(DICT["ads_cost"], 0, 100, 5, 1)
delivery_cost_int = st.sidebar.slider(DICT["delivery_cost"], 0, 100, 2, 1)

# --- Convert Integers to Decimals for Calculation ---
tax_rate = tax_rate_int / 100
app_rate = app_rate_int / 100
fixed_cost_rate = fixed_cost_rate_int / 100
desired_profit = desired_profit_int / 100
ads_cost = ads_cost_int / 100
delivery_cost = delivery_cost_int / 100
# ----------------------------------------------------

# Display Summary
total_required_rate = (tax_rate_int + app_rate_int + fixed_cost_rate_int + desired_profit_int + ads_cost_int + delivery_cost_int)
st.sidebar.info(f"{DICT['total_rate_info']} {total_required_rate:.1f}%")

# --- 📊 Main Dashboard Area ---

col1, col2 = st.columns(2)

# --- Section 1: Pricing Analysis ---

with col1:
    st.header(DICT["section1"])
    
    # Pass decimal rates to calculation function
    ideal_price, ideal_cmv = calculate_ideal_price(dish_cost, tax_rate, app_rate, fixed_cost_rate, desired_profit, ads_cost, delivery_cost)
    
    # Calculate current CMV and Profit based on the CURRENT price
    current_cmv = (dish_cost / current_price) * 100 if current_price > 0 else 0
    
    st.subheader(DICT["curr_perf"])
    
    st.metric(label=DICT["price_label"], value=f"R$ {current_price:.2f}")
    st.metric(label=DICT["cmv_label"], value=f"{current_cmv:.1f}%", delta_color="inverse")
    
    if current_cmv > 35:
        st.error(DICT["cmv_warning_high"])
    elif current_cmv < 25:
         st.success(DICT["cmv_warning_low"])
    
    st.markdown("---")
    
    st.subheader(DICT["ideal_recommendation"])
    
    if ideal_price > 0:
        st.success(f"**{DICT['ideal_price']}** R$ {ideal_price:.2f}")
        st.info(f"**{DICT['target_cmv']}** {ideal_cmv:.1f}%")

        # Price Breakdown Table 
        st.markdown(f"#### {DICT['price_breakdown']}")
        data = {
            'Component': [
                DICT["breakdown_cmv"], 
                DICT["breakdown_tax"], 
                DICT["breakdown_app"], 
                DICT["breakdown_fixed"], 
                DICT["breakdown_ads"], 
                DICT["breakdown_delivery"],
                DICT["breakdown_profit"]
            ],
            'Value (R$)': [
                dish_cost,
                ideal_price * tax_rate, # Use decimal rate for calculation
                ideal_price * app_rate,
                ideal_price * fixed_cost_rate,
                ideal_price * ads_cost,
                ideal_price * delivery_cost,
                ideal_price * desired_profit
            ],
            'Rate (%)': [
                ideal_cmv,
                tax_rate_int, # Use integer rate for display
                app_rate_int,
                fixed_cost_rate_int,
                ads_cost_int,
                delivery_cost_int,
                desired_profit_int
            ]
        }
        df = pd.DataFrame(data)
        df.columns = ['Component', 'Value (R$)', 'Rate (%)']
        st.dataframe(df.set_index('Component'), use_container_width=True)
        
    else:
        st.error(DICT["error_rate"])

# --- Section 2: Promotion Simulator ---

with col2:
    st.header(DICT["section2"])
    
    st.markdown(f"**{DICT['coupon_sim']}** R$ {current_price:.2f}")
    
    # Discount slider as an integer 0 to 100%
    discount_rate_int = st.slider(DICT["discount_label"], 0, 100, 20, 1)
    
    # Calculate promotion results
    price_after_discount, discount_value, discount_rate = simulate_promotion(current_price, discount_rate_int)
    
    # Total percentage costs (Excludes desired profit, includes new configs)
    total_rates_dec = tax_rate + app_rate + fixed_cost_rate + ads_cost + delivery_cost
    new_net_profit_value = (price_after_discount * (1 - total_rates_dec)) - dish_cost 
    
    new_cmv_percent = (dish_cost / price_after_discount) * 100 if price_after_discount > 0 else 0

    st.markdown(f"### {DICT['impact_metrics']}")
    
    st.metric(label=DICT["price_after_coupon"], value=f"R$ {price_after_discount:.2f}", delta=f"-R$ {discount_value:.2f}")
    st.metric(label=DICT["new_cmv"], value=f"{new_cmv_percent:.1f}%", delta_color="inverse")
    st.metric(label=DICT["new_profit"], value=f"R$ {new_net_profit_value:.2f}", delta_color="off")

    st.markdown("---")
    
    # Break-even Volume Increase Analysis (English)
    st.subheader(DICT["breakeven_title"])
    
    try:
        # Calculate original Net Profit per unit using the decimal cost structure
        original_net_profit_per_unit = (current_price * (1 - total_rates_dec)) - dish_cost
        
        loss_per_unit = original_net_profit_per_unit - new_net_profit_value
        
        if new_net_profit_value > 0 and original_net_profit_per_unit > 0:
            volume_increase_needed = loss_per_unit / new_net_profit_value 
            
            st.warning(DICT["breakeven_alert"])
            st.markdown(DICT["breakeven_text"] % {
                "discount_rate": f"{discount_rate_int}%", # Display integer value
                "increase_needed": f"{(volume_increase_needed * 100):.0f}% more than usual"
            })

        elif new_net_profit_value <= 0:
            st.error(DICT["risk_alert"])
        else:
             st.info(DICT["error_zero"])

    except ZeroDivisionError:
        st.error("Cannot calculate break-even point. Check if the initial net profit is zero or negative.")
