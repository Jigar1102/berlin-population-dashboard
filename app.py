import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="Berlin Demographics", layout="wide")

# --- DATA LOADING ---
@st.cache_data
def load_and_clean_data():
    try:
        # 1. Try loading with Latin-1 encoding (Standard for German CSVs)
        df = pd.read_csv('Population_Berlin.csv', encoding='latin1')
        
        # 2. AGGRESSIVE COLUMN CLEANING
        # This removes newlines, extra spaces, and weird characters from headers
        df.columns = df.columns.str.replace(r'\n', ' ', regex=True)
        df.columns = df.columns.str.replace(r'\s+', ' ', regex=True).str.strip()
        
        # 3. RENAME FOR STREAMLIT (Using the exact strings from your CSV)
        # We use a dictionary that maps "Old Name" to "Clean Name"
        rename_map = {
            'Postleitzah': 'Zip_Code',
            'Bezirk': 'District',
            'Ins- gesamt': 'Total',
            'unter 6': 'Age_0_6',
            'Darunter weiblich': 'Female'
        }
        df.rename(columns=rename_map, inplace=True)
        
        # Calculate Male population if not present
        if 'Male' not in df.columns:
            df['Male'] = df['Total'] - df['Female']
            
        return df
    except Exception as e:
        st.error(f"Error loading data: {e}")
        return None

df = load_and_clean_data()

if df is not None:
    # --- DASHBOARD UI ---
    st.title("🏙️ Berlin Population Dashboard")
    
    # Sidebar Filters
    st.sidebar.header("Filters")
    district_choice = st.sidebar.multiselect(
        "Select Districts", 
        options=sorted(df['District'].unique()), 
        default=df['District'].unique()[:3] # Default to first 3
    )
    
    # Filter Data
    filtered_df = df[df['District'].isin(district_choice)]
    
    if not filtered_df.empty:
        # Metrics
        col1, col2, col3 = st.columns(3)
        col1.metric("Selected Population", f"{filtered_df['Total'].sum():,}")
        col2.metric("Total Districts", len(district_choice))
        col3.metric("Female %", f"{(filtered_df['Female'].sum()/filtered_df['Total'].sum()*100):.1f}%")
        
        # Plot 1: Bar Chart
        st.subheader("Population by District")
        fig1 = px.bar(
            filtered_df.groupby('District')['Total'].sum().reset_index(),
            x='District', y='Total', color='District',
            text_auto='.2s'
        )
        st.plotly_chart(fig1, use_container_width=True)
        
        # Plot 2: Gender Distribution
        st.subheader("Gender Balance")
        gender_data = pd.DataFrame({
            'Gender': ['Male', 'Female'],
            'Count': [filtered_df['Male'].sum(), filtered_df['Female'].sum()]
        })
        fig2 = px.pie(gender_data, values='Count', names='Gender', hole=0.4, color_discrete_sequence=['skyblue', 'salmon'])
        st.plotly_chart(fig2)
    else:
        st.warning("Please select at least one district in the sidebar.")