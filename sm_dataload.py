import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import os

# Page configuration
st.set_page_config(page_title="CSV Data Processor", page_icon="📊", layout="wide")

# Title
st.title("📊 CSV Data Processing & Visualization App")
st.markdown("---")

# Initialize session state
if 'df' not in st.session_state:
    st.session_state.df = None
if 'filtered_df' not in st.session_state:
    st.session_state.filtered_df = None

# Sidebar for file input
st.sidebar.header("📁 Data Input")
input_method = st.sidebar.radio(
    "Choose input method:",
    ["Upload File", "File Path"]
)

# File loading section
if input_method == "Upload File":
    uploaded_file = st.file_uploader("Choose a CSV file", type=["csv"])
    
    if uploaded_file is not None:
        if st.button("📥 Load Uploaded File"):
            try:
                st.session_state.df = pd.read_csv(uploaded_file)
                st.session_state.filtered_df = None
                st.success("✅ File loaded successfully!")
                st.rerun()
            except Exception as e:
                st.error(f"❌ Error loading file: {str(e)}")
else:
    file_path = st.text_input("Enter CSV file path:", placeholder="e.g., /path/to/your/file.csv")
    
    if file_path:
        if st.button("📥 Load File from Path"):
            try:
                if os.path.exists(file_path):
                    st.session_state.df = pd.read_csv(uploaded_file)
                    st.session_state.filtered_df = None
                    st.success("✅ File loaded successfully!")
                    st.rerun()
                else:
                    st.error("❌ File not found. Please check the path.")
            except Exception as e:
                st.error(f"❌ Error loading file: {str(e)}")

# Main app - only show if data is loaded
if st.session_state.df is not None:
    df = st.session_state.df
    
    # Create tabs for different functionalities
    tab1, tab2, tab3 = st.tabs(["📋 Data Preview", "🔍 Filter Data", "📈 Create Chart"])
    
    # ========== TAB 1: Data Preview ==========
    with tab1:
        # Show basic info
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Total Rows", df.shape[0])
        with col2:
            st.metric("Total Columns", df.shape[1])
        with col3:
            st.metric("Memory Usage", f"{df.memory_usage(deep=True).sum() / 1024**2:.2f} MB")
        
        st.subheader("📋 Data Preview")
        st.dataframe(df.head(100), use_container_width=True)
        
        with st.expander("📊 Data Statistics"):
            st.write(df.describe())
        
        with st.expander("📝 Data Info"):
            buffer = pd.io.common.StringIO()
            df.info(buf=buffer)
            st.text(buffer.getvalue())
        
        with st.expander("⬇️ Download Data"):
            csv = df.to_csv(index=False).encode('utf-8')
            st.download_button(
                label="Download CSV",
                data=csv,
                file_name='data.csv',
                mime='text/csv'
            )
    
    # ========== TAB 2: Filter Data ==========
    with tab2:
        st.subheader("🔍 Filter Data by Column Values")
        
        filter_col1, filter_col2 = st.columns([1, 2])
        
        with filter_col1:
            selected_column = st.selectbox(
                "Select column to filter by:",
                options=df.columns.tolist(),
                key="filter_column"
            )
        
        with filter_col2:
            unique_values = df[selected_column].dropna().unique()
            try:
                unique_values = sorted(unique_values)
            except:
                pass
            
            selected_values = st.multiselect(
                f"Select values from '{selected_column}':",
                options=unique_values,
                key="filter_values"
            )
        
        col_btn1, col_btn2, col_btn3 = st.columns(3)
        with col_btn1:
            apply_filter = st.button("🔎 Apply Filter", type="primary", key="apply_filter_btn")
        with col_btn2:
            clear_filter = st.button("🔄 Clear Filter", key="clear_filter_btn")
        with col_btn3:
            reset_data = st.button("🗑️ Reset All", key="reset_btn")
        
        # Filter logic
        if apply_filter and selected_values:
            st.session_state.filtered_df = df[df[selected_column].isin(selected_values)]
            st.success(f"✅ Filtered to {len(st.session_state.filtered_df)} rows")
        elif clear_filter or not selected_values:
            st.session_state.filtered_df = None
            st.info("📊 Showing all data (no filter applied)")
        
        if reset_data:
            st.session_state.df = None
            st.session_state.filtered_df = None
            st.success("🗑️ Data reset. Please load a new file.")
            st.rerun()
        
        # Display working dataframe
        working_df = st.session_state.filtered_df if st.session_state.filtered_df is not None else df
        
        if st.session_state.filtered_df is not None:
            st.markdown("---")
            st.subheader("📊 Filtered Results")
            filter_info = f"Filtering by **{selected_column}** ∈ [{', '.join(map(str, selected_values))}]"
            st.info(filter_info)
            
            fcol1, fcol2 = st.columns(2)
            with fcol1:
                st.metric("Filtered Rows", working_df.shape[0])
            with fcol2:
                st.metric("Rows Removed", df.shape[0] - working_df.shape[0])
            
            st.dataframe(working_df, use_container_width=True)
            
            with st.expander("⬇️ Download Filtered Data"):
                csv = working_df.to_csv(index=False).encode('utf-8')
                st.download_button(
                    label="Download Filtered CSV",
                    data=csv,
                    file_name=f'filtered_data.csv',
                    mime='text/csv'
                )
    
    # ========== TAB 3: Create Chart ==========
    with tab3:
        st.subheader("📈 Create Chart Visualization")
        st.markdown("*Group data by a categorical column and aggregate numerical values*")
        
        working_df = st.session_state.filtered_df if st.session_state.filtered_df is not None else df
        
        # Identify column types
        categorical_cols = working_df.select_dtypes(include=['object', 'category', 'string']).columns.tolist()
        numeric_cols = working_df.select_dtypes(include=['number']).columns.tolist()
        
        if not categorical_cols or not numeric_cols:
            st.warning("⚠️ Chart creation requires at least one categorical column and one numerical column.")
        else:
            # Column selection row
            col1, col2 = st.columns(2)
            
            with col1:
                # Categorical column for x-axis
                x_column = st.selectbox(
                    "📌 Select Categorical Column:",
                    options=categorical_cols,
                    help="Choose a string/category column to group data by",
                    key="chart_x_col"
                )
            
            with col2:
                # Numerical column for y-axis
                y_column = st.selectbox(
                    "📊 Select Numerical Column:",
                    options=numeric_cols,
                    help="Choose a numerical column to aggregate",
                    key="chart_y_col"
                )
            
            # Aggregation method selection
            agg_methods = {
                "Average (Mean)": "mean",
                "Sum": "sum",
                "Minimum": "min",
                "Maximum": "max",
                "Count": "count",
                "Median": "median"
            }
            
            agg_label = st.selectbox(
                "🔢 Select Aggregation Method:",
                options=list(agg_methods.keys()),
                index=0,
                help="Choose how to aggregate the numerical values",
                key="chart_agg"
            )
            agg_func = agg_methods[agg_label]
            
            # ========== CHART TYPE SELECTION ==========
            st.markdown("---")
            st.subheader("🎨 Chart Type Selection")
            
            chart_type = st.radio(
                "Select chart type:",
                ["📊 Bar Chart", "📈 Line Chart", "🥧 Pie Chart"],
                horizontal=True,
                key="chart_type_selector"
            )
            
            # Chart customization options
            with st.expander("🎨 Chart Customization"):
                ccol1, ccol2 = st.columns(2)
                with ccol1:
                    chart_title = st.text_input(
                        "Chart Title:", 
                        value=f"{agg_label} of {y_column} by {x_column}",
                        key="chart_title_input"
                    )
                    color_scheme = st.selectbox(
                        "Color Scheme:",
                        options=px.colors.named_colorscales(),
                        index=px.colors.named_colorscales().index('Viridis') if 'Viridis' in px.colors.named_colorscales() else 0,
                        key="chart_color"
                    )
                with ccol2:
                    show_values = st.checkbox("Show values on chart", value=True, key="show_values_chk")
                    if chart_type != "🥧 Pie Chart":
                        orientation = st.radio("Bar/Line Orientation:", ["vertical", "horizontal"], horizontal=True, key="chart_orientation")
                    else:
                        orientation = "vertical"
            
            # Generate chart button
            if st.button("🚀 Generate Chart", type="primary", key="generate_chart_btn"):
                try:
                    # Perform aggregation
                    if agg_func == "count":
                        aggregated = working_df.groupby(x_column)[y_column].count().reset_index()
                    else:
                        aggregated = working_df.groupby(x_column)[y_column].agg(agg_func).reset_index()
                    
                    aggregated.columns = [x_column, y_column]
                    
                    # Sort data for better visualization
                    aggregated = aggregated.sort_values(by=y_column, ascending=False)
                    
                    # Create chart based on selected type
                    if chart_type == "📊 Bar Chart":
                        if orientation == "horizontal":
                            fig = px.bar(
                                aggregated,
                                x=y_column,
                                y=x_column,
                                orientation='h',
                                title=chart_title,
                                labels={x_column: x_column, y_column: f"{agg_label}({y_column})"},
                                color=x_column,
                                color_discrete_sequence=px.colors.qualitative.Set3
                            )
                            fig.update_layout(xaxis_title=f"{agg_label}({y_column})", yaxis_title=x_column)
                        else:
                            fig = px.bar(
                                aggregated,
                                x=x_column,
                                y=y_column,
                                title=chart_title,
                                labels={x_column: x_column, y_column: f"{agg_label}({y_column})"},
                                color=x_column,
                                color_discrete_sequence=px.colors.qualitative.Set3
                            )
                            fig.update_layout(xaxis_title=x_column, yaxis_title=f"{agg_label}({y_column})")
                        
                        if show_values:
                            fig.update_traces(
                                texttemplate='%{y:.2f}' if orientation == "vertical" else '%{x:.2f}',
                                textposition='outside'
                            )
                    
                    elif chart_type == "📈 Line Chart":
                        fig = px.line(
                            aggregated,
                            x=x_column,
                            y=y_column,
                            title=chart_title,
                            labels={x_column: x_column, y_column: f"{agg_label}({y_column})"},
                            markers=True,
                            line_shape='linear'
                        )
                        fig.update_layout(
                            xaxis_title=x_column,
                            yaxis_title=f"{agg_label}({y_column})",
                            hovermode='x unified'
                        )
                        
                        if show_values:
                            fig.update_traces(
                                texttemplate='%{y:.2f}',
                                textposition='top center'
                            )
                    
                    elif chart_type == "🥧 Pie Chart":
                        # Pie charts work best with fewer categories
                        if len(aggregated) > 10:
                            st.warning(f"⚠️ Pie charts work best with fewer categories. You have {len(aggregated)} categories.")
                        
                        fig = px.pie(
                            aggregated,
                            values=y_column,
                            names=x_column,
                            title=chart_title,
                            color=x_column,
                            color_discrete_sequence=px.colors.qualitative.Set3,
                            hole=0.3  # Donut chart style
                        )
                        
                        if show_values:
                            fig.update_traces(
                                textposition='inside',
                                textinfo='percent+label',
                                hovertemplate='<b>%{label}</b><br>Value: %{value:.2f}<br>Percentage: %{percent}<extra></extra>'
                            )
                    
                    # Update layout for all chart types
                    fig.update_layout(
                        hovermode='closest',
                        template='plotly_white',
                        showlegend=True if chart_type == "🥧 Pie Chart" else False,
                        height=500
                    )
                    
                    # Display chart
                    st.plotly_chart(fig, use_container_width=True)
                    
                    # Chart type info
                    chart_info = {
                        "📊 Bar Chart": "Best for comparing values across categories",
                        "📈 Line Chart": "Best for showing trends across ordered categories",
                        "🥧 Pie Chart": "Best for showing proportions of a whole"
                    }
                    st.info(f"💡 **{chart_type}**: {chart_info[chart_type]}")
                    
                    # Show aggregated data table
                    with st.expander("📋 View Aggregated Data"):
                        st.dataframe(aggregated, use_container_width=True)
                        
                        # Download aggregated data
                        csv = aggregated.to_csv(index=False).encode('utf-8')
                        st.download_button(
                            label="⬇️ Download Aggregated Data",
                            data=csv,
                            file_name=f'aggregated_{x_column}_{y_column}.csv',
                            mime='text/csv'
                        )
                    
                    # Download chart as image
                    with st.expander("📥 Download Chart Image"):
                        st.info("Right-click on the chart and select 'Save as image' or use the download button in the chart toolbar")
                    
                except Exception as e:
                    st.error(f"❌ Error generating chart: {str(e)}")
                    st.info("💡 Tip: Make sure your selected columns contain valid data for aggregation.")
        
        # Quick stats for selected columns
        if categorical_cols and numeric_cols:
            with st.expander("📊 Quick Column Statistics"):
                s_col1, s_col2 = st.columns(2)
                with s_col1:
                    st.write(f"**{x_column}** (Categorical)")
                    st.write(f"• Unique values: {working_df[x_column].nunique()}")
                    st.write(f"• Most common: {working_df[x_column].mode().iloc[0] if not working_df[x_column].mode().empty else 'N/A'}")
                with s_col2:
                    st.write(f"**{y_column}** (Numerical)")
                    st.write(f"• Mean: {working_df[y_column].mean():.2f}")
                    st.write(f"• Median: {working_df[y_column].median():.2f}")
                    st.write(f"• Min/Max: {working_df[y_column].min():.2f} / {working_df[y_column].max():.2f}")

else:
    st.info("👆 Upload a file or enter a path to get started!")
    st.markdown("""
    ### ✨ Features:
    - 📋 **Data Preview**: View your CSV data with statistics
    - 🔍 **Filter Data**: Filter rows by column values
    - 📈 **Create Charts**: Generate interactive bar, line, or pie charts with aggregation
    """)

# Footer
st.markdown("---")
st.markdown("*Built with Streamlit & Plotly • For file path method, ensure the app has access to the specified directory*")