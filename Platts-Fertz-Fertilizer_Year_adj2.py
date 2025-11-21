# -*- coding: utf-8 -*-
"""
Created on Mon Sep  9 12:42:02 2024

@author: JulianoSilva
"""
import spgci as ci
import pandas
from datetime import date, timedelta
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
from matplotlib.font_manager import FontProperties
import matplotlib.dates as mdates
import numpy
import traceback
from datetime import datetime
import datetime
from matplotlib.ticker import MaxNLocator
import warnings
warnings.filterwarnings("ignore")
import matplotlib.patches as patches

def declaring_variables():
    global working_dir
    global complete_ticker_list
    global complete_ticker_list_grains
    global market_data_categories
    global market_data_directories
    global data_categories_list
    global df_concat
    global df_concat_pxchange
    global df_concat_pxchange_noperc
    global df_concat_pxchange_noperc_8w
    global df_concat_pxchange_noperc_12w
    global df_concat_pxchange_usd
    global concat_df
    global final_df_downside
    global df_concat_pxchange_noperc_downside
    global df_concat_pxchange_noperc_downside_8w
    global df_concat_pxchange_noperc_downside_12w
    
    working_dir = "C:/Users/JulianoCandido/OneDrive - Fertistream Commodities Holdings/Documents/Urea/Prices/"
    
    username = 'j.candido@fertistream.com' 
    password = 'Iowa2021$' 
    apikey = "WewGtpMxSrZXwYaFbKxQ"
    
    ci.set_credentials(username, password, apikey)
    
    #Connecting to PLATTS API
    market_data_directories = ci.MarketData()
    
    #Once connected, navigate into folder 'FT', or Fertilizers
    market_data_categories = market_data_directories.get_mdcs()
    data_categories_list = ('FT', 'GRC')
    
    #this will retrieve all the available tickers for this group called 'FT'
    complete_ticker_lista = market_data_directories.get_symbols(mdc = "FT")
    
    complete_ticker_list_grains = market_data_directories.get_symbols(mdc = "GRC") 
    
    complete_ticker_list = pandas.concat([complete_ticker_lista, complete_ticker_list_grains], ignore_index=True)
    
    concat_df = pandas.DataFrame()
    df_concat = pandas.DataFrame()
    df_concat_pxchange = pandas.DataFrame()
    
    df_concat_pxchange_usd = pandas.DataFrame()
    df_concat_pxchange_noperc = pandas.DataFrame()
    df_concat_pxchange_noperc_8w = pandas.DataFrame()
    df_concat_pxchange_noperc_12w = pandas.DataFrame()
    final_df_downside = pandas.DataFrame()
    df_concat_pxchange_noperc_downside = pandas.DataFrame()
    df_concat_pxchange_noperc_downside_8w = pandas.DataFrame()
    df_concat_pxchange_noperc_downside_12w = pandas.DataFrame()

    return df_concat
    
declaring_variables()

def calculate_crop_year(row):
    if row['month'] >= 6:
        return f"{row['year']}-{row['year'] + 1}"
    else:
        return f"{row['year'] - 1}-{row['year']}"
    
def calculate_custom_weeknum(date):
    # Define the start of the "crop year" as June 1st for the date's year
    crop_year_start = pandas.Timestamp(year=date.year, month=6, day=1)
    
    # Adjust for dates before June by setting them to the previous year's June
    if date < crop_year_start:
        crop_year_start = crop_year_start.replace(year=date.year - 1)
    
    # Calculate the number of full weeks since the crop year start
    week_number = ((date - crop_year_start).days // 7) + 1
    
    # Wrap week numbers around to 1-52
    return (week_number - 1) % 52 + 1

def f1_printing_charts_seasonal(name):
    
    # Current date formatted as "MMM/DD" (e.g., "Jun/26")
    current_date = datetime.datetime.now()  # Gets current date (June 26, 2025, per your input)
    
    formatted_current_date = current_date.strftime('%b/%d')  # Formats to "Jun/26"
    
    # Get yesterday's date
    yesterday_date = current_date - timedelta(days = 7)
    
    # Format yesterday's date as "MMM/DD" (e.g., "Jun/25")
    formatted_yesterday_date = yesterday_date.strftime('%b/%d')
    
    current_week = current_date.isocalendar().week  # ISO week number (26 for June 26, 2025)

    current_week += -1

    #this will be the symbols retrieved
    db_pivot = pandas.pivot_table(df, 
                                values = 'value', 
                                index = ['assessDate'],
                                columns=['bate'], 
                                aggfunc = numpy.mean) 
    
    db_pivot.reset_index(inplace = True)
    db_pivot['year'] = db_pivot['assessDate'].dt.year
    db_pivot['weeknum'] = db_pivot['assessDate'].dt.isocalendar().week
    db_pivot['c'] = (db_pivot['h'] + db_pivot['l'])/2
    
    db_pivot_b = pandas.pivot_table(db_pivot, 
                                values = 'c', 
                                index = ['weeknum'],
                                columns = ['year'], 
                                aggfunc = numpy.mean)
    
    
    #fill all empty values in columns excluding in column 2024    
    db_pivot_b.loc[:, db_pivot_b.columns != 2025] = db_pivot_b.loc[:, db_pivot_b.columns != '2025'].fillna(method='ffill')
    
    #dividing by the 1st row to create the index
    db_pivot2 = db_pivot_b.div(db_pivot_b.iloc[0])
    
    db_pivot2.fillna('', inplace = True)
    db_pivot2.replace('', numpy.nan, inplace = True)
    db_pivot2 = db_pivot2.astype(float)
    
    try:
        db_pivot2.drop(columns = [2021, 2022], inplace = True)
    except:
        pass
    
    db_pivot2['Avg 10Y Ex 21 and 22'] = db_pivot2.drop(2025, axis=1).mean(axis=1)

    db_pivot2['Min'] = db_pivot2.drop(2025, axis=1).min(axis = 1)
    db_pivot2['Max'] = db_pivot2.drop(2025, axis=1).max(axis = 1)
    try:
        db_pivot2 = db_pivot2[[2014, 2015, 2016, 2017, 2018, 2019, 2020, 2023, 2024, 2025, 'Avg 10Y Ex 21 and 22', 'Max', 'Min']]
    except:
        db_pivot2 = db_pivot2[[2017, 2018, 2019, 2020, 2023, 2024, 2025, 'Avg 10Y Ex 21 and 22', 'Max', 'Min']]
    db_pivot2.reset_index(inplace = True)
    
    current_week_data = db_pivot2[db_pivot2['weeknum'] == current_week]
    current_week_data['datetime'] = formatted_yesterday_date

    db_pivot2 = db_pivot2.astype(float)
  
    start_date = pandas.Timestamp('2025-01-01')
    
    # Convert week numbers to dates by adding the appropriate number of days (weeks * 7)
    db_pivot2['Date'] = start_date + pandas.to_timedelta(db_pivot2['weeknum'] * 7 - 7, unit='D')
    db_pivot2['Formatted Date'] = db_pivot2['Date']
    try:
        db_pivot2 = db_pivot2[['Formatted Date', 2024, 2025,2014, 2015, 2016, 2017, 2018, 2019, 2020, 2023,  'Avg 10Y Ex 21 and 22', 'Max', 'Min']]
    except:
        db_pivot2 = db_pivot2[['Formatted Date', 2024, 2025, 2017, 2018, 2019, 2020, 2023,  'Avg 10Y Ex 21 and 22', 'Max', 'Min']]
    
    fig, ax = plt.subplots()
    
    db_pivot2.plot(x = 'Formatted Date',          
                     ylabel = "% change from 1 Jan", 
                     xlabel = "",
                     fontsize = 10,
                     ax=ax,
                     linewidth = 0.3).legend(bbox_to_anchor = (1, 1), fontsize = 7)
    
    
    if not db_pivot2.empty:
        for column in ['Avg 10Y Ex 21 and 22', 2024, 2025]:
            x = current_week_data['datetime'].iloc[0]  # Date of the current week
            y = current_week_data[column].iloc[0]      # Value for the column in the current week
            y_per = (y - 1)*100
            
            # Add annotation slightly above the point
            plt.annotate(f'{y_per:.0f}%',  # Label text (e.g., "2024: value")
                         xy = (x, y),             # Position of the point
                         xytext = (0, 5),        # Offset: 10 points above
                         textcoords = 'offset points',  # Interpret xytext as offset
                         ha = 'center',           # Center horizontally
                         va = 'bottom',           # Align bottom of text to point
                         fontsize = 10,           # Font size
                         color = 'green' if column == 2025 else 'grey' if column == 2024 else 'black',
                         bbox = dict(boxstyle='square, pad=0.1', facecolor='white', alpha=0.8, edgecolor='none'))  # Color per line
    
    plt.rcParams['font.family'] = 'calibri' 
     
  #  plt.fill_between(x = db_pivot2['Formatted Date'], y1 = db_pivot2['Min'], y2 = db_pivot2['Max'], color = 'white')
    
    for line in ax.get_lines():
        if line.get_label() == '2025':
            line.set_linewidth(1.5)
            line.set_color('green')
            
    for line in ax.get_lines():
        if line.get_label() == '2024':
            line.set_linewidth(1.5)
            line.set_color('darkgrey')
            
    for line in ax.get_lines():
        if line.get_label() == 'Avg 10Y Ex 21 and 22':
            line.set_linewidth(1)
            line.set_linestyle('dashed')
            line.set_color('black')
            
    for line in ax.get_lines():
        if line.get_label() == 'Max' or line.get_label() == 'Min':
            line.set_linewidth(0.01)
            line.set_color('black')
            
       
    # Set axis tick colors to dark grey
    ax.tick_params(axis='x', colors = 'darkgrey', which='both', length=0)
    ax.tick_params(axis='y', colors = 'darkgrey')
    
    # Set axis label colors to dark grey
    ax.xaxis.label.set_color('darkgrey')
    ax.yaxis.label.set_color('darkgrey')
            
    handles, labels = ax.get_legend_handles_labels()
    
    # Remove the last two rows (items) from the legend
    handles = handles[:-2]
    labels = labels[:-2]
    
    # Format with 1 decimal place
    ax.yaxis.set_major_formatter(PercentFormatter(xmax = 1, decimals = 0))
    
    # Set global legend font color via rcParams
    plt.rcParams['legend.edgecolor'] = 'black'  # Optional: Add an edge color to the legend box
    plt.rcParams['legend.labelcolor'] = 'grey'  # Set font color for legend text
    
    # Create the legend with only the desired rows
    ax.legend(handles, labels, loc='upper right', fontsize='small', ncol=3, bbox_to_anchor=(0.8, -0.08), frameon=False)
    
    # Keep only the left (y-axis) and bottom (x-axis) spines
    ax.spines['top'].set_visible(False)   # Remove top spine
    ax.spines['right'].set_visible(False) # Remove right spine

    # Make all the spines (borders) thinner
    for spine in ax.spines.values():
        spine.set_linewidth(0.3)  # Set the thickness (e.g., 0.5 for thinner)
    
    # Optionally, you can also remove ticks if needed
  #  ax.tick_params(left = False, bottom = False)

    x_min, x_max = ax.get_xlim()
    y_min, y_max = ax.get_ylim()

    # Adjust layout to prevent overlap
    plt.tight_layout()
    plt.title(name + " | Indexed Price Seasonality (ex 21-22)", color='grey', fontsize=12, fontweight='bold')
    square = patches.Rectangle((0.1 ,0.14), 0.1, 0.1, linewidth = 1, edgecolor='none', transform=fig.transFigure,
                          facecolor='white', alpha=1,)  # alpha controls opacity (0 to 1)

    # Add the square to the plot
    fig.add_artist(square)
    plt.savefig(working_dir + "//seasonal_charts//" 
                + name + " Seasonality Prices", dpi = 200,bbox_inches = 'tight')
    plt.show()

def f3_plotting_tables_probabilities(name, df):
    global final_df

    db_pivot = pandas.pivot_table(df, 
                                values = 'value', 
                                index = ['assessDate'],
                                columns = ['bate'], 
                                aggfunc = numpy.mean) 

    db_pivot.reset_index(inplace = True)
    
    db_pivot['assessDate'] = pandas.to_datetime(db_pivot['assessDate'])
    db_pivot['year'] = db_pivot['assessDate'].dt.year
    db_pivot['month'] = db_pivot['assessDate'].dt.month
    
    db_pivot['fertz_year'] = db_pivot.apply(calculate_crop_year, axis=1)
    
    db_pivot['weeknum'] = db_pivot['assessDate'].apply(calculate_custom_weeknum)
    
    db_pivot['c'] = (db_pivot['h'] + db_pivot['l'])/2
    
    db_pivot_b = pandas.pivot_table(db_pivot, 
                                values = 'c', 
                                index = ['weeknum'],
                                columns = ['fertz_year'], 
                                aggfunc = numpy.mean)
    try:
        db_pivot_b.drop(columns = ['2022-2023', '2021-2022'], inplace = True)
    except:
        pass
    
    # Select all columns except '2024-2025' for forward filling
    columns_to_fill = db_pivot_b.columns.difference(['2025-2026'])
    
    # Apply forward fill only on selected columns
    db_pivot_b[columns_to_fill] = db_pivot_b[columns_to_fill].fillna(method='ffill')
    
    db_pivot_b.to_csv(working_dir + "//probabilities//csvs//" + name + ".csv", index = True)
    
    # Get today's date
    today = datetime.datetime.today()
    
    # Define the custom start of the "week year" as June 1 of the current year
    week_year_start = pandas.Timestamp(year=today.year, month = 6, day = 1)
    
    # Adjust if today's date is before June 1, by setting the start to June 1 of the previous year
    if today < week_year_start:
        week_year_start = week_year_start.replace(year=today.year - 1)
    
    # Calculate the current custom week number
    current_week_number = ((today - week_year_start).days // 7)+1
    
    # Adding 4 weeks to this current week number as per your example
    date_4W = current_week_number + 4
    date_8W = current_week_number + 8
    date_12W = current_week_number + 12

    filter_values = [current_week_number,date_4W, date_8W, date_12W]
   
    db_pivot_b.reset_index(inplace = True)

    filtered_df = db_pivot_b[db_pivot_b['weeknum'].isin(filter_values)]


    # Subtracting all rows from the first row
    first_row = filtered_df.iloc[0]  # Get the first row
    result_df = filtered_df - first_row  # Subtract the first row from all rows
    
    # Function to count negative numbers and valid columns
    def calculate_probability(row):
        # Count negative numbers in the row
        negative_count = (row > 0).sum()
        
        # Count the number of valid (non-null) numbers in the row
        valid_count = row.count()
        
        # Calculate the probability, avoiding division by zero
        probability = negative_count / valid_count if valid_count > 0 else 0
        
        return probability
    
    result_df.drop(columns=['weeknum'], inplace=True)
    
    # Apply the function across rows and create a new column 'Probability of Upside'
    result_df['Upside Prob.'] = result_df.apply(calculate_probability, axis = 1)

    # Format the final column as percentage
    result_df['Upside Prob.'] = result_df['Upside Prob.'].apply(lambda x: f"{x:.0%}")
  #  print(result_df)
    result_df.to_csv(working_dir + "//latest_data//" + name + "_f3_result_df.csv", index = True)

    # Keep only the last column and rename it
    final_df = result_df[['Upside Prob.']]
    final_df.reset_index(inplace = True)

    # Function to generate the desired names
    def generate_names(index):
        if index == 0:
            return None  # Assuming you want to leave the first cell empty
        else:
            weeks_from_now = (index + 0) * 4  # Calculate the number of weeks
            return f"+{weeks_from_now} wks"

    # Apply the function to create a new column 'Names'
    final_df['Names'] = [generate_names(i) for i in range(len(final_df))]
    final_df.rename(columns={'index': 'Week #'}, inplace=True)
    final_df.iat[0, 2] = 'Current Week'
    final_df = final_df[['Names', 'Upside Prob.']]
    
    final_df.rename(columns = {'Names': 'Period'}, inplace = True)
    final_df = final_df.iloc[1:]

    # Create a figure and axes for the table
    largura = 1.7
    altura = 0.8
    fig, ax = plt.subplots(figsize=(largura, altura))
    
    # Create a color array for the table background (separate rows)
    colors = [['whitesmoke' for _ in range(final_df.shape[1])] for _ in range(final_df.shape[0])]

    # Create a table instance
    table = ax.table(cellText = final_df.values, colLabels = final_df.columns, loc = 'center', cellColours =colors,)
    
 #   #adjust column size
    table.auto_set_column_width(col  = list(range(len(final_df.columns))))
        
   # Set font size
    font_size = 10
    for (i, j), cell in table.get_celld().items():
        cell.set_fontsize(font_size)
        cell.set_edgecolor('none')  # Remove borders
        cell.set_text_props(ha = 'center', va = 'center', color = 'grey') 
        cell.set_facecolor('whitesmoke')

   # # Adjust layout and hide axes
    ax.axis('off')
        
    # Save the figure as an image
    plt.savefig(working_dir + "//probabilities//" + name + ".jpg", dpi = 600, pad_inches = 0,bbox_inches = 'tight')
    
    return final_df
    
def f3b_preparing_summarytables_probabilities(name, df):
    global df_concat
    df_transposed = df.transpose()
    df_transposed.reset_index(inplace = True)
    df_transposed.iloc[1,0] = name
    df_dropped = df_transposed.drop(index = 0)
    
    df_concat = pandas.concat([df_concat, df_dropped])
    return df_concat

def f3c_plotting_summarytables_probabilities(df_concat):
    #rename all columns to the right names
    df_concat.columns = ['Prices - Probability of Upside', '+4 wks', '+8 wks', '+12 wks']
    
    #reorder by 8 weeks
    df_concat.sort_values(by = '+8 wks', ascending = False, inplace = True)

    replace_dict = {'Wkly': '',
                    'Granular Urea': 'Gran',
                    'Prilled Urea': 'Prill',
                    'FOB': 'fob',
                    'FCA': 'fca',
                    'CFR': 'cfr'}

    df_concat['Prices - Probability of Upside'] = df_concat['Prices - Probability of Upside'].replace(replace_dict, regex=True)
    
    df_concat = df_concat[~df_concat['Prices - Probability of Upside'].str.contains('Netback', case=False, na=False)]

    #create figue
    fig, ax = plt.subplots(figsize = (1.7, 0.8))
    
    # Create a color array for the table background (separate rows)
    colors = [['whitesmoke' for _ in range(df_concat.shape[1])] for _ in range(df_concat.shape[0])]

    # Create a table instance
    table = ax.table(cellText = df_concat.values, colLabels = df_concat.columns, loc = 'center', cellColours =colors,)
    
    #adjust column size
    table.auto_set_column_width(col  = list(range(len(df_concat.columns))))
        
    #Set font size
    font_size = 10
    for (i, j), cell in table.get_celld().items():
        cell.set_fontsize(font_size)
        cell.set_edgecolor('none')  # Remove borders
        cell.set_text_props(ha = 'left', va = 'center', color = 'grey') 
        cell.set_facecolor('whitesmoke')

   # # Adjust layout and hide axes
    ax.axis('off')
        
    # Save the figure as an image
    plt.savefig(working_dir + "//probabilities//summary_probabilities.jpg", dpi = 600, pad_inches = 0,bbox_inches = 'tight')
    
    return df_concat
    
def f4_plotting_tables_price_change(name, df):
    global final_df_pxchange
    db_pivot = pandas.pivot_table(df, 
                                values = 'value', 
                                index = ['assessDate'],
                                columns = ['bate'], 
                                aggfunc = numpy.mean) 

    db_pivot.reset_index(inplace = True)
    db_pivot['assessDate'] = pandas.to_datetime(db_pivot['assessDate'])
    
    #calculate the year,month, fertilizer year, week number based on fertilizer year
    db_pivot['year'] = db_pivot['assessDate'].dt.year
    db_pivot['month'] = db_pivot['assessDate'].dt.month
    db_pivot['fertz_year'] = db_pivot.apply(calculate_crop_year, axis=1)
    db_pivot['weeknum'] = db_pivot['assessDate'].apply(calculate_custom_weeknum)
    
    db_pivot['c'] = (db_pivot['h'] + db_pivot['l'])/2
    
    db_pivot_b = pandas.pivot_table(db_pivot, 
                                values = 'c', 
                                index = ['weeknum'],
                                columns = ['fertz_year'], 
                                aggfunc = numpy.mean)
    try:
        db_pivot_b.drop(columns = ['2022-2023', '2021-2022'], inplace = True)
    except:
        pass
    #save the latest available data in csv
    db_pivot_b.to_csv(working_dir + "//latest_data//" + name + "_pivotted.csv", index = True)
    # Select all columns except '2024-2025' for forward filling
    columns_to_fill = db_pivot_b.columns.difference(['2025-2026'])
    
    # Apply forward fill only on selected columns
    db_pivot_b[columns_to_fill] = db_pivot_b[columns_to_fill].fillna(method='ffill')

    # Get today's date
    today = datetime.datetime.today()
    
    # Define the custom start of the "week year" as June 1 of the current year
    week_year_start = pandas.Timestamp(year=today.year, month=6, day=1)
    
    # Adjust if today's date is before June 1, by setting the start to June 1 of the previous year
    if today < week_year_start:
        week_year_start = week_year_start.replace(year=today.year - 1)
    
    # Calculate the current custom week number
    current_week_number = ((today - week_year_start).days // 7) +1
    
    # Adding 4 weeks to this current week number as per your example
    date_4W = current_week_number + 4
    date_8W = current_week_number + 8
    date_12W = current_week_number + 12
    
    filter_values = [current_week_number,date_4W, date_8W, date_12W]

    db_pivot_b.reset_index(inplace = True)

    filtered_df = db_pivot_b[db_pivot_b['weeknum'].isin(filter_values)]
 #   print("F4")
   # print(filtered_df)

    # Subtracting all rows from the first row
    first_row = filtered_df.iloc[0]  # Get the first row
    result_df = (filtered_df / first_row)-1  # Subtract the first row from all rows
    
    result_df.drop(columns = ['weeknum', "2025-2026"], inplace = True)
    result_df['Avg. Change'] = result_df.mean(axis = 1)
    
    # Format the final column as percentage
    result_df['Avg. Change'] = result_df['Avg. Change'].apply(lambda x: f"{x:.0%}")

    # Keep only the last column and rename it
    final_df = result_df[['Avg. Change']]
    
    final_df.reset_index(inplace = True)

    # Function to generate the desired names
    def generate_names(index):
        if index == 0:
            return None  # Assuming you want to leave the first cell empty
        else:
            weeks_from_now = (index + 0) * 4  # Calculate the number of weeks
            return f"+{weeks_from_now} wks"

    # Apply the function to create a new column 'Names'
    final_df['Names'] = [generate_names(i) for i in range(len(final_df))]
    final_df.rename(columns={'index': 'Week #'}, inplace=True)
    final_df.iat[0, 2] = 'Current Week'
    final_df = final_df[['Names', 'Avg. Change']]
    
    final_df.rename(columns = {'Names': 'Period'}, inplace = True)
    final_df = final_df.iloc[1:]
    final_df.to_csv(working_dir + "//latest_data//" + name + "_f4_result_df.csv", index = True)
  #  print(final_df)

    # Create a figure and axes for the table
    largura = 1.7
    altura = 0.8
    fig, ax = plt.subplots(figsize=(largura, altura))
    
    # Create a color array for the table background (separate rows)
    colors = [['whitesmoke' for _ in range(final_df.shape[1])] for _ in range(final_df.shape[0])]

    # Create a table instance
    table = ax.table(cellText = final_df.values, colLabels = final_df.columns, loc = 'center', cellColours =colors,)
    
    #adjust column size
    table.auto_set_column_width(col  = list(range(len(final_df.columns))))
        
   # Set font size
    font_size = 10
    for (i, j), cell in table.get_celld().items():
        cell.set_fontsize(font_size)
        cell.set_edgecolor('none')  # Remove borders
        cell.set_text_props(ha = 'center', va = 'center',color='grey') 
        cell.set_facecolor('whitesmoke')
        
   # # Adjust layout and hide axes
    ax.axis('off')
    
    fig.patch.set_alpha(0) 
    # Save the figure as an image
    plt.savefig(working_dir + "//priceschange//" + name + ".jpg", dpi = 600, pad_inches = 0,bbox_inches = 'tight', transparent = True)
    final_df_pxchange = final_df

    return final_df_pxchange

def f4b_preparing_summarytables_pricechange(name, df):
    global df_concat_pxchange
    df_transposed = df.transpose()
    df_transposed.reset_index(inplace = True)
    df_transposed.iloc[1,0] = name
    df_dropped = df_transposed.drop(index = 0)
    
    df_concat_pxchange = pandas.concat([df_concat_pxchange, df_dropped])
    return df_concat_pxchange

def f4c_plotting_summarytables_pricechange(df_concat_pxchange):
    #rename all columns to the right names
    df_concat_pxchange.columns = ['Prices - Seasonal Price Change', '+4 wks', '+8 wks', '+12 wks']
    
    #reorder by 8 weeks
    df_concat_pxchange.sort_values(by = '+8 wks', ascending = False, inplace = True)

    replace_dict = {'Wkly': '',
                    'Granular Urea': 'Gran',
                    'Prilled Urea': 'Prill',
                    'FOB': 'fob',
                    'FCA': 'fca',
                    'CFR': 'cfr'}

    df_concat_pxchange['Prices - Seasonal Price Change'] = df_concat_pxchange['Prices - Seasonal Price Change'].replace(replace_dict, regex=True)
    
    df_concat_pxchange = df_concat_pxchange[~df_concat_pxchange['Prices - Seasonal Price Change'].str.contains('Netback', case = False, na=False)]

    #create figue
    fig, ax = plt.subplots(figsize = (1.7, 0.8))
    
    # Create a color array for the table background (separate rows)
    colors = [['whitesmoke' for _ in range(df_concat_pxchange.shape[1])] for _ in range(df_concat_pxchange.shape[0])]

    # Create a table instance
    table = ax.table(cellText = df_concat_pxchange.values, colLabels = df_concat_pxchange.columns, loc = 'center', cellColours =colors,)
    
    #adjust column size
    table.auto_set_column_width(col  = list(range(len(df_concat_pxchange.columns))))
        
    #Set font size
    font_size = 10
    for (i, j), cell in table.get_celld().items():
        cell.set_fontsize(font_size)
        cell.set_edgecolor('none')  # Remove borders
        cell.set_text_props(ha = 'left', va = 'center', color = 'grey') 
        cell.set_facecolor('whitesmoke')

   # # Adjust layout and hide axes
    ax.axis('off')
        
    # Save the figure as an image
    plt.savefig(working_dir + "//priceschange//summary_pricechange.jpg", dpi = 600, pad_inches = 0, bbox_inches = 'tight')
    
    #rename columns for merging later
    df_concat_pxchange = df_concat_pxchange.rename(columns={'Prices - Seasonal Price Change': 'Ticker name_x'})
    
    return df_concat_pxchange

def f5_plotting_tables_price_change_usd(name, df):
    global final_df_pxchange_usd
    db_pivot = pandas.pivot_table(df, 
                                values = 'value', 
                                index = ['assessDate'],
                                columns = ['bate'], 
                                aggfunc = numpy.mean) 
    
    db_pivot.reset_index(inplace = True)
    db_pivot['assessDate'] = pandas.to_datetime(db_pivot['assessDate'])
    db_pivot['year'] = db_pivot['assessDate'].dt.year
    
    #calculate the year,month, fertilizer year, week number based on fertilizer year
    db_pivot['year'] = db_pivot['assessDate'].dt.year
    db_pivot['month'] = db_pivot['assessDate'].dt.month
    db_pivot['fertz_year'] = db_pivot.apply(calculate_crop_year, axis=1)
    db_pivot['weeknum'] = db_pivot['assessDate'].apply(calculate_custom_weeknum)
    
    db_pivot['c'] = (db_pivot['h'] + db_pivot['l'])/2
    
    db_pivot_b = pandas.pivot_table(db_pivot, 
                                values = 'c', 
                                index = ['weeknum'],
                                columns = ['fertz_year'], 
                                aggfunc = numpy.mean)
    try:
        db_pivot_b.drop(columns = ['2022-2023', '2021-2022'], inplace = True)
    except:
        pass

   # Select all columns except '2024-2025' for forward filling
    columns_to_fill = db_pivot_b.columns.difference(['2025-2026'])
   
   # Apply forward fill only on selected columns
    db_pivot_b[columns_to_fill] = db_pivot_b[columns_to_fill].fillna(method = 'ffill')

   # Get today's date
    today = datetime.datetime.today()
   
   # Define the custom start of the "week year" as June 1 of the current year
    week_year_start = pandas.Timestamp(year=today.year, month=6, day=1)
   
   # Adjust if today's date is before June 1, by setting the start to June 1 of the previous year
    if today < week_year_start:
       week_year_start = week_year_start.replace(year=today.year - 1)
   
   # Calculate the current custom week number
    current_week_number = ((today - week_year_start).days // 7) +1
   
   # Adding 4 weeks to this current week number as per your example
    date_4W = current_week_number + 4
    date_8W = current_week_number + 8
    date_12W = current_week_number + 12

    filter_values = [current_week_number,date_4W, date_8W, date_12W]

    db_pivot_b.reset_index(inplace = True)
    

    filtered_df = db_pivot_b[db_pivot_b['weeknum'].isin(filter_values)]
 #   print("F5")
   # print(filtered_df)

    # Subtracting all rows from the first row
    first_row = filtered_df.iloc[0]  # Get the first row
    result_df = (filtered_df - first_row)-1  # Subtract the first row from all rows
    
    result_df.drop(columns=['weeknum', '2025-2026'], inplace = True)
    result_df['Avg. Change'] = result_df.mean(axis = 1)
    
    # Format the final column as percentage
    result_df['Avg. Change'] = result_df['Avg. Change'].apply(lambda x: f"{x:.0f}")
 #   print(result_df)

    # Keep only the last column and rename it
    final_df = result_df[['Avg. Change']]
    
    final_df.reset_index(inplace = True)
    

    # Function to generate the desired names
    def generate_names(index):
        if index == 0:
            return None  # Assuming you want to leave the first cell empty
        else:
            weeks_from_now = (index + 0) * 4  # Calculate the number of weeks
            return f"+{weeks_from_now} wks"

    # Apply the function to create a new column 'Names'
    final_df['Names'] = [generate_names(i) for i in range(len(final_df))]
    final_df.rename(columns={'index': 'Week #'}, inplace=True)
    final_df.iat[0, 2] = 'Current Week'
    final_df = final_df[['Names', 'Avg. Change']]
    
    final_df.rename(columns = {'Names': 'Period'}, inplace = True)
    final_df = final_df.iloc[1:]    
    final_df.to_csv(working_dir + "//latest_data//" + name + "_f5_result_df.csv", index = True)

    # Create a figure and axes for the table
    largura = 1.7
    altura = 0.8
    fig, ax = plt.subplots(figsize=(largura, altura))
    
    # Create a color array for the table background (separate rows)
    colors = [['whitesmoke' for _ in range(final_df.shape[1])] for _ in range(final_df.shape[0])]

    # Create a table instance
    table = ax.table(cellText = final_df.values, colLabels = final_df.columns, loc = 'center', cellColours =colors,)
    
    #adjust column size
    table.auto_set_column_width(col  = list(range(len(final_df.columns))))
        
   # Set font size
    font_size = 10
    for (i, j), cell in table.get_celld().items():
        cell.set_fontsize(font_size)
        cell.set_edgecolor('none')  # Remove borders
        cell.set_text_props(ha = 'center', va = 'center',color='grey') 
        cell.set_facecolor('whitesmoke')
        
   # # Adjust layout and hide axes
    ax.axis('off')
    
    fig.patch.set_alpha(0) 
    # Save the figure as an image
    plt.savefig(working_dir + "//priceschange_usd//" + name + ".jpg", dpi = 600, pad_inches = 0,bbox_inches = 'tight', transparent = True)
    final_df_pxchange_usd = final_df

    return final_df_pxchange_usd

def f5b_preparing_summarytables_pricechange_usd(name, df):
    global df_concat_pxchange_usd
    df_transposed = df.transpose()
    df_transposed.reset_index(inplace = True)
    df_transposed.iloc[1,0] = name
    df_dropped = df_transposed.drop(index = 0)
    
    df_concat_pxchange_usd = pandas.concat([df_concat_pxchange_usd, df_dropped])
    return df_concat_pxchange_usd

def f5c_plotting_summarytables_pricechange_usd(df_concat_pxchange_usd):
    #rename all columns to the right names
    df_concat_pxchange_usd.columns = ['Prices - Seasonal Price Change in $/ton', '+4 wks', '+8 wks', '+12 wks']
    
    #reorder by 8 weeks
    df_concat_pxchange_usd.sort_values(by = '+8 wks', ascending = False, inplace = True)

    replace_dict = {'Wkly': '',
                    'Granular Urea': 'Gran',
                    'Prilled Urea': 'Prill',
                    'FOB': 'fob',
                    'FCA': 'fca',
                    'CFR': 'cfr'}

    df_concat_pxchange_usd['Prices - Seasonal Price Change in $/ton'] = df_concat_pxchange_usd['Prices - Seasonal Price Change in $/ton'].replace(replace_dict, regex=True)
    
    df_concat_pxchange_usd = df_concat_pxchange_usd[~df_concat_pxchange_usd['Prices - Seasonal Price Change in $/ton'].str.contains('Netback', case = False, na=False)]
    

    #create figue
    fig, ax = plt.subplots(figsize = (1.7, 0.8))
    
    # Create a color array for the table background (separate rows)
    colors = [['whitesmoke' for _ in range(df_concat_pxchange_usd.shape[1])] for _ in range(df_concat_pxchange_usd.shape[0])]

    # Create a table instance
    table = ax.table(cellText = df_concat_pxchange_usd.values, colLabels = df_concat_pxchange_usd.columns, loc = 'center', cellColours =colors,)
    
    #adjust column size
    table.auto_set_column_width(col  = list(range(len(df_concat_pxchange_usd.columns))))
        
    #Set font size
    font_size = 10
    for (i, j), cell in table.get_celld().items():
        cell.set_fontsize(font_size)
        cell.set_edgecolor('none')  # Remove borders
        cell.set_text_props(ha = 'left', va = 'center', color = 'grey') 
        cell.set_facecolor('whitesmoke')

   # # Adjust layout and hide axes
    ax.axis('off')
        
    # Save the figure as an image
    plt.savefig(working_dir + "//priceschange_usd//summary_pricechange_usd.jpg", dpi = 600, pad_inches = 0, bbox_inches = 'tight')
    
    #rename columns for merging later
    df_concat_pxchange_usd = df_concat_pxchange_usd.rename(columns={'Prices - Seasonal Price Change in $/ton': 'Ticker name'})
    
    return df_concat_pxchange_usd

def f2_printing_charts_cfr(name):
    global df_latestprice
    global df_latestprice_concat
    df_latestprice = pandas.DataFrame([[None, None]],columns=['Name', 'Price'])
    #this will be the symbols retrieved
    db_pivot = pandas.pivot_table(df, 
                                values = 'value', 
                                index = ['assessDate'],
                                columns=['bate'], 
                                aggfunc = numpy.mean) 
    
    db_pivot.reset_index(inplace = True)
    db_pivot['year'] = db_pivot['assessDate'].dt.year
    db_pivot['weeknum'] = db_pivot['assessDate'].dt.isocalendar().week
    db_pivot['c'] = (db_pivot['h'] + db_pivot['l'])/2
    
    db_pivot2 = pandas.pivot_table(db_pivot, 
                                values = 'c', 
                                index = ['weeknum'],
                                columns = ['year'], 
                                aggfunc = numpy.mean)
    #fill all empty values in columns excluding in column 2024    
    db_pivot2.loc[:, db_pivot2.columns != 2025] = db_pivot2.loc[:, db_pivot2.columns != '2025'].fillna(method='ffill')
    
    db_pivot2.fillna('', inplace = True)
    db_pivot2.replace('', numpy.nan, inplace = True)
    db_pivot2 = db_pivot2.astype(float)
    
    try:
        db_pivot2.drop(columns = [2021, 2022], inplace = True)
    except:
        pass
    db_pivot2['Avg 10Y Ex 21 and 22'] = db_pivot2.drop(2025, axis=1).mean(axis=1)
    db_pivot2['Min'] = db_pivot2.min(axis = 1)
    db_pivot2['Max'] = db_pivot2.max(axis = 1)
    
    # Get today's date
    today = datetime.datetime.today()
    
    # Define the custom start of the "week year" as June 1 of the current year
    week_year_start = pandas.Timestamp(year=today.year, month=1, day=1)
    
    # Calculate the current custom week number
    current_week_number = ((today - week_year_start).days // 7) +1
    current_week_number_last = current_week_number -1
    
    # Adding 4 weeks to this current week number as per your example
    date_W = current_week_number + 0

    filter_values = [current_week_number, date_W]
    
    db_pivot2.reset_index(inplace = True)

    filtered_df = db_pivot2[db_pivot2['weeknum'].isin(filter_values)]

    latest_price = filtered_df.loc[current_week_number_last, 2025]

    df_latestprice.iloc[0, 0] = name  # Assign x to first row, first column
    df_latestprice.iloc[0, 1] = latest_price  # Assign y to first row, second column
    replace_dict = {'Wkly': '',
                    'Granular Urea': 'Gran',
                    'Prilled Urea': 'Prill',
                    'FOB': 'fob',
                    'FCA': 'fca',
                    'CFR': 'cfr'}

    df_latestprice['Name'] = df_latestprice['Name'].replace(replace_dict, regex=True)
    
    df_latestprice = df_latestprice[~df_latestprice['Name'].str.contains('Netback', case=False, na=False)]
    
    df_latestprice_concat = pandas.concat([df_latestprice_concat, df_latestprice], ignore_index=True)
    
    df_latestprice = pandas.DataFrame()
    
    db_pivot2 = db_pivot2[[2024, 2025, 'Avg 10Y Ex 21 and 22', 'Max', 'Min']]
  
    db_pivot2.reset_index(inplace = True)
    db_pivot2 = db_pivot2.astype(float)
  
    start_date = pandas.Timestamp('2025-01-01')
    
    # Convert week numbers to dates by adding the appropriate number of days (weeks * 7)
    db_pivot2['Date'] = start_date + pandas.to_timedelta(db_pivot2['index'] * 7 - 7, unit='D')
    db_pivot2['Formatted Date'] = db_pivot2['Date'].dt.strftime('%b/%d')
    
    db_pivot2 = db_pivot2[['Formatted Date', 2024, 2025, 'Avg 10Y Ex 21 and 22', 'Max', 'Min']]
    
    fig, ax = plt.subplots()
    
    db_pivot2.plot(x = 'Formatted Date',          
                     ylabel = "$/ton", 
                     xlabel = "",
                     fontsize = 10,
                     ax=ax,
                     linewidth = 0.3).legend(bbox_to_anchor = (1, 1), fontsize=7)
    
    plt.rcParams['font.family'] = 'calibri' 
     
    plt.fill_between(x = db_pivot2['Formatted Date'], y1 = db_pivot2['Min'], y2 = db_pivot2['Max'], color = 'whitesmoke')
    
    for line in ax.get_lines():
        if line.get_label() == '2025':
            line.set_linewidth(1.5)
            line.set_color('green')
            
    for line in ax.get_lines():
        if line.get_label() == '2024':
            line.set_linewidth(1.5)
            line.set_color('darkgrey')
            
    for line in ax.get_lines():
        if line.get_label() == 'Avg 10Y Ex 21 and 22':
            line.set_linewidth(1)
            line.set_linestyle('dashed')
            line.set_color('black')
            
    for line in ax.get_lines():
        if line.get_label() == 'Max' or line.get_label() == 'Min':
            line.set_linewidth(0.01)
            line.set_color('black')
            
    handles, labels = ax.get_legend_handles_labels()
    
    # Remove the last two rows (items) from the legend
    handles = handles[:-2]
    labels = labels[:-2]
    
    # Set global legend font color via rcParams
    plt.rcParams['legend.edgecolor'] = 'black'  # Optional: Add an edge color to the legend box
    plt.rcParams['legend.labelcolor'] = 'grey'  # Set font color for legend text
    
    # Create the legend with only the desired rows
    ax.legend(handles, labels, 
              loc = 'upper right',
              fontsize = 'small', 
              ncol = 3,  
              bbox_to_anchor = (0.8, -0.08), 
              frameon = False)
    
    # Keep only the left (y-axis) and bottom (x-axis) spines
    ax.spines['top'].set_visible(False)   # Remove top spine
    ax.spines['right'].set_visible(False) # Remove right spine
    
    # Make all the spines (borders) thinner
    for spine in ax.spines.values():
        spine.set_linewidth(0.3)  # Set the thickness (e.g., 0.5 for thinner)
    
    # Optionally, you can also remove ticks if needed
    ax.tick_params(left=False, bottom=False)
    
    plt.title(name + " Prices (Ex 21-22)", color = 'grey', fontsize=12, fontweight='bold')
    
    plt.savefig(working_dir + "//prices_charts//" 
                + name + " Prices", dpi = 200,bbox_inches = 'tight')
    plt.show()
    return df_latestprice_concat

def f7_merging_summary_tables():
    
    #fixing column names
    print("aaaaaa")
    
    df_concat2 = df_concat.rename(columns = {'Prices - Probability of Upside': 'Ticker name'})
    
    df_concat_pxchange2 = df_concat_pxchange.rename(columns = {'Prices - Seasonal Price Change': 'Ticker name'})
    df_concat_pxchange_usd2 = df_concat_pxchange_usd.rename(columns = {'Prices - Seasonal Price Change in $/ton': 'Ticker name'})
    
    df_latestprice_concat2 = df_latestprice_concat.rename(columns = {'Name': 'Ticker name'})
    
    merged_df = df_concat2.merge(df_concat_pxchange2, on = 'Ticker name', how='left')
    
    merged_df3 = merged_df.merge(df_concat_pxchange_usd2, on='Ticker name', how='left')
    
    merged_df2 = merged_df3.merge(df_latestprice_concat2, on='Ticker name', how='left')
    merged_df2 = merged_df2.drop_duplicates(subset=['Ticker name'], keep='first')
    print(merged_df2)
   
    
    merged_df2['Price % Change'] = merged_df2['Ticker name']
    
    merged_df2['Price Change in $/ton'] = merged_df2['Ticker name']
    
    merged_df2 = merged_df2.rename(columns = {'Ticker name': 'Prices - Probability of Upside'})
    
    merged_df2.drop(columns = ['Price % Change', 'Price Change in $/ton'], inplace = True)
       
    #rename all columns
    merged_df2.rename(columns={'Prices - Probability of Upside': "Region", '+4 wks_x': 'Upside Prob 4wks', '+8 wks_x': 'Upside Prob 8wks', '+12 wks_x': 'Upside Prob 12wks',
                               '+4 wks_y': '% Px change potent. 4 wks', '+8 wks_y': '% Px change potent. 8 wks', '+12 wks_y': '% Px change potent. 12wks',
                               '+4 wks': 'Px change potent. 4 wks', '+8 wks': 'Px change potent. 8 wks', '+12 wks': ' Px change potent. 12wks'}, inplace=True)
   
    #reorder by 8 weeks
    merged_df2.sort_values(by = 'Upside Prob 8wks', ascending = False, inplace = True)
    
    #remove China
    merged_df2 = merged_df2[~merged_df2.isin(['Prill Ex-works China Domestic (Shandong) Yuan ']).any(axis=1)]

    merged_df2 = merged_df2[~merged_df2.isin(['Gran fca France Eur ']).any(axis=1)]
    
    #remove All netbacks
    merged_df1 = merged_df2[~merged_df2.astype(str).apply(lambda row: any('Netback' in str(val) for val in row), axis=1)]
    
    merged_df2 = merged_df1.dropna(subset=['Price'])
    
    merged_df2['Price'] = merged_df2['Price'].astype(int)
    
    columns = merged_df2.columns.tolist()

    # Move 'Price' to second position
    columns.remove('Price')
    new_columns = [columns[0], 'Price'] + columns[1:]
    
    # Reorder DataFrame
    merged_df2 = merged_df2[new_columns]
    
    
    fig, ax = plt.subplots(figsize = (1.7, 0.8))
    
    # Create a color array for the table background (separate rows)
    colors = [['whitesmoke' for _ in range(merged_df2.shape[1])] for _ in range(merged_df2.shape[0])]

    # Create a table instance
    table = ax.table(cellText = merged_df2.values, colLabels = merged_df2.columns, loc = 'center', cellColours =colors,)
    
    #adjust column size
    table.auto_set_column_width(col  = list(range(len(merged_df2.columns))))
        
    #Set font size
    font_size = 10
    for (i, j), cell in table.get_celld().items():
        cell.set_fontsize(font_size)
        cell.set_edgecolor('none')  # Remove borders
        cell.set_text_props(ha = 'left', va = 'center', color = 'grey') 
        cell.set_facecolor('whitesmoke')
        cell.get_text().set_horizontalalignment('right')

   # # Adjust layout and hide axes
    ax.axis('off')
    # Save the figure as an image
    plt.savefig(working_dir + "//summary_variations.jpg", dpi = 600, pad_inches = 0, bbox_inches = 'tight') 
 
def f8_plotting_tables_probabilities_no_perc(name, df, number_of_weeks, weeksnumbername):
    global final_df
    global probability
    db_pivot = pandas.pivot_table(df, 
                                values = 'value', 
                                index = ['assessDate'],
                                columns = ['bate'], 
                                aggfunc = numpy.mean) 
    db_pivot.reset_index(inplace = True)
    
    db_pivot['assessDate'] = pandas.to_datetime(db_pivot['assessDate'])
    db_pivot['year'] = db_pivot['assessDate'].dt.year
    db_pivot['month'] = db_pivot['assessDate'].dt.month
    db_pivot['fertz_year'] = db_pivot.apply(calculate_crop_year, axis=1)
    
    db_pivot['weeknum'] = db_pivot['assessDate'].apply(calculate_custom_weeknum)
    
    db_pivot['c'] = (db_pivot['h'] + db_pivot['l'])/2
    
    db_pivot_b = pandas.pivot_table(db_pivot, 
                                values = 'c', 
                                index = ['weeknum'],
                                columns = ['fertz_year'], 
                                aggfunc = numpy.mean)
    try:
        db_pivot_b.drop(columns = ['2022-2023', '2021-2022'], inplace = True)
    except:
        pass
    
    # Select all columns except '2024-2025' for forward filling
    columns_to_fill = db_pivot_b.columns.difference(['2025-2026'])
    
    # Apply forward fill only on selected columns
    db_pivot_b[columns_to_fill] = db_pivot_b[columns_to_fill].fillna(method='ffill')
    
    db_pivot_b.to_csv(working_dir + "//probabilities//csvs//" + name + ".csv", index = True)
    
    # Get today's date
    today = datetime.datetime.today()
    
    # Define the custom start of the "week year" as June 1 of the current year
    week_year_start = pandas.Timestamp(year=today.year, month=6, day=1)
    
    # Adjust if today's date is before June 1, by setting the start to June 1 of the previous year
    if today < week_year_start:
        week_year_start = week_year_start.replace(year=today.year - 1)
    
    # Calculate the current custom week number
    current_week_number = ((today - week_year_start).days // 7) +1
    
    # Adding 4 weeks to this current week number as per your example
    date_W = current_week_number + number_of_weeks

    filter_values = [current_week_number, date_W]
   
    db_pivot_b.reset_index(inplace = True)

    filtered_df = db_pivot_b[db_pivot_b['weeknum'].isin(filter_values)]
    
    filtered_df.reset_index(inplace = True)
    filtered_df.drop(columns=['index'], inplace=True)
  
    latest_price = filtered_df.loc[1, '2025-2026']
    
    # Subtracting all rows from the first row
    first_row = filtered_df.iloc[0]  # Get the first row
    
    result_df = (filtered_df / first_row)-1  # Subtract the first row from all rows
    
    # Function to count negative numbers and valid columns
    def calculate_probability(row):
        global probability
        # Count negative numbers in the row
        negative_count = (row > 0).sum()
        
        # Count the number of valid (non-null) numbers in the row
        valid_count = 10
        
        # Calculate the probability, avoiding division by zero
        probability = negative_count / valid_count if valid_count > 0 else 0
        
        return probability
    
    result_df.drop(columns=['weeknum'], inplace=True)

    # Apply the function across rows and create a new column 'Probability of Upside'
    result_df['Upside Prob.'] = result_df.apply(calculate_probability, axis = 1)

    value = result_df.loc[1, 'Upside Prob.']
    print(value)
    if value > 0.59:
        print("maior")
        if 1 in result_df.index:
            print("yes")
            mask = result_df.loc[1] < 0.1
            columns_to_drop = mask[mask].index
            result_df = result_df.drop(columns = columns_to_drop)
            try:
                result_df = result_df.drop(columns = '2012-2013')
            except:
                pass
            
            result_df['Avg Change'] = result_df.drop(columns = ['Upside Prob.']).mean(axis=1)
            change = result_df.loc[1, 'Avg Change']
  
            # Keep only the last column and rename it
            final_df = result_df[['Avg Change']]
            final_df.reset_index(inplace = True)
        
            # Create a figure and axes for the table
            largura = 1.7
            altura = 0.8
            fig, ax = plt.subplots(figsize = (largura, altura))
            
            # Create a color array for the table background (separate rows)
            colors = [['whitesmoke' for _ in range(final_df.shape[1])] for _ in range(final_df.shape[0])]
        
            # Create a table instance
            table = ax.table(cellText = final_df.values, colLabels = final_df.columns, loc = 'center', cellColours =colors,)
            
         #   #adjust column size
            table.auto_set_column_width(col  = list(range(len(final_df.columns))))
                
           # Set font size
            font_size = 10
            for (i, j), cell in table.get_celld().items():
                cell.set_fontsize(font_size)
                cell.set_edgecolor('none')  # Remove borders
                cell.set_text_props(ha = 'center', va = 'center', color = 'grey') 
                cell.set_facecolor('whitesmoke')
        
           # # Adjust layout and hide axes
            ax.axis('off')
                
            # Save the figure as an image
            final_df.loc[0, 'Avg Change'] = latest_price
            final_df.loc[len(final_df), 'Avg Change'] = probability
            
            return final_df
        
    elif value < 0.61:
        print("menor")
        final_df = pandas.DataFrame()
        return final_df
    
def f8b_preparing_summarytables_probabilities_no_perc(name, df):
    global df_concat_pxchange_noperc
    try:
        df_transposed = df.transpose()       
        df_transposed.reset_index(inplace = True)  
        df_transposed.iloc[1,0] = name      
        df_dropped = df_transposed.drop(index = 0)
        df_concat_pxchange_noperc = pandas.concat([df_concat_pxchange_noperc, df_dropped])
        return df_concat_pxchange_noperc
    except:
        return df_concat_pxchange_noperc

def f8c_plotting_summarytables_probabilities_no_perc(df_concat_pxchange_noperc):
    #rename all columns to the right names
    df_concat_pxchange_noperc.columns = ['Prices - Seasonal Price Change','Current Price', 'Upside potential', 'Upside Prob.']
    
    #creating column with potential price
    df_concat_pxchange_noperc['Upside $/ton'] = (df_concat_pxchange_noperc['Current Price'] * df_concat_pxchange_noperc['Upside potential'])+df_concat_pxchange_noperc['Current Price']

    #reorder by 8 weeks
    df_concat_pxchange_noperc.sort_values(by = 'Upside potential', ascending = False, inplace = True)

    #cleaning region names
    replace_dict = {'Wkly': '',
                    'Granular Urea': 'Gran',
                    'Prilled Urea': 'Prill',
                    'FOB': 'fob',
                    'FCA': 'fca',
                    'CFR': 'cfr'}
    
    df_concat_pxchange_noperc['Prices - Seasonal Price Change'] = df_concat_pxchange_noperc['Prices - Seasonal Price Change'].replace(replace_dict, regex=True)
    
    #formating numbers
    df_concat_pxchange_noperc[['Current Price', 'Upside $/ton']] = df_concat_pxchange_noperc[['Current Price', 'Upside $/ton']].round(1)
    
    #formatting rows as percentages
    df_concat_pxchange_noperc[['Upside Prob.', 'Upside potential']] = df_concat_pxchange_noperc[['Upside Prob.', 'Upside potential']].apply(lambda x: x.map(lambda y: f"{y:.0%}"))
    
    #removing useless values
    df_concat_pxchange_noperc = df_concat_pxchange_noperc.drop_duplicates(subset=['Prices - Seasonal Price Change'], keep='first')
    
    #Renaming first row
    df_concat_pxchange_noperc = df_concat_pxchange_noperc.rename(columns={'Prices - Seasonal Price Change': 'Region'})
    
    #reordering the columns
    df_concat_pxchange_noperc.insert(2, 'Upside Prob.', df_concat_pxchange_noperc.pop('Upside Prob.'))
    
    df_concat_pxchange_noperc.rename(columns={'Region': 'Next 4 weeks - Region'}, inplace=True)

    #create figue
    fig, ax = plt.subplots(figsize = (1.7, 0.8))
    
    # Create a color array for the table background (separate rows)
    colors = [['whitesmoke' for _ in range(df_concat_pxchange_noperc.shape[1])] for _ in range(df_concat_pxchange_noperc.shape[0])]

    # Create a table instance
    table = ax.table(cellText = df_concat_pxchange_noperc.values, colLabels = df_concat_pxchange_noperc.columns, loc = 'center', cellColours =colors,)
    
    #adjust column size
    table.auto_set_column_width(col  = list(range(len(df_concat_pxchange_noperc.columns))))
        
    #Set font size
    font_size = 10
    for (i, j), cell in table.get_celld().items():
        cell.set_fontsize(font_size)
        cell.set_edgecolor('none')  # Remove borders
        cell.set_text_props(ha = 'left', va = 'center', color = 'grey') 
        cell.set_facecolor('whitesmoke')

    #Adjust layout and hide axes
    ax.axis('off')
       
    # Save the figure as an image
    plt.savefig(working_dir + "//probabilities_no_perc//4weeks_upside_prices.jpg", dpi = 600, pad_inches = 0, bbox_inches = 'tight')
    
    return df_concat_pxchange_noperc

def f8_8w_plotting_tables_probabilities_no_perc(name, df, number_of_weeks, weeksnumbername):
    global final_df
    global probability
  #  print(name)
    db_pivot = pandas.pivot_table(df, 
                                values = 'value', 
                                index = ['assessDate'],
                                columns = ['bate'], 
                                aggfunc = numpy.mean) 

    db_pivot.reset_index(inplace = True)
    
    db_pivot['assessDate'] = pandas.to_datetime(db_pivot['assessDate'])
    db_pivot['year'] = db_pivot['assessDate'].dt.year
    db_pivot['month'] = db_pivot['assessDate'].dt.month
    
    db_pivot['fertz_year'] = db_pivot.apply(calculate_crop_year, axis=1)
    
    db_pivot['weeknum'] = db_pivot['assessDate'].apply(calculate_custom_weeknum)
    
    db_pivot['c'] = (db_pivot['h'] + db_pivot['l'])/2
    
    db_pivot_b = pandas.pivot_table(db_pivot, 
                                values = 'c', 
                                index = ['weeknum'],
                                columns = ['fertz_year'], 
                                aggfunc = numpy.mean)
    try:
        db_pivot_b.drop(columns = ['2022-2023', '2021-2022'], inplace = True)
    except:
        pass
    
    # Select all columns except '2024-2025' for forward filling
    columns_to_fill = db_pivot_b.columns.difference(['2025-2026'])
    
    # Apply forward fill only on selected columns
    db_pivot_b[columns_to_fill] = db_pivot_b[columns_to_fill].fillna(method='ffill')
    
    db_pivot_b.to_csv(working_dir + "//probabilities//csvs//" + name + ".csv", index = True)
    
    # Get today's date
    today = datetime.datetime.today()
    
    # Define the custom start of the "week year" as June 1 of the current year
    week_year_start = pandas.Timestamp(year=today.year, month=6, day=1)
    
    # Adjust if today's date is before June 1, by setting the start to June 1 of the previous year
    if today < week_year_start:
        week_year_start = week_year_start.replace(year=today.year - 1)
    
    # Calculate the current custom week number
    current_week_number = ((today - week_year_start).days // 7) +1
    
    # Adding 4 weeks to this current week number as per your example
    date_W = current_week_number + number_of_weeks

    filter_values = [current_week_number, date_W]
   
    db_pivot_b.reset_index(inplace = True)

    filtered_df = db_pivot_b[db_pivot_b['weeknum'].isin(filter_values)]
    
    filtered_df.reset_index(inplace = True)
    filtered_df.drop(columns=['index'], inplace=True)
  
    latest_price = filtered_df.loc[1, '2025-2026']
    
    # Subtracting all rows from the first row
    first_row = filtered_df.iloc[0]  # Get the first row
    
    result_df = (filtered_df / first_row)-1  # Subtract the first row from all rows
    
    # Function to count negative numbers and valid columns
    def calculate_probability(row):
        global probability
        # Count negative numbers in the row
        negative_count = (row > 0).sum()
        
        # Count the number of valid (non-null) numbers in the row
        valid_count = 10
        
        # Calculate the probability, avoiding division by zero
        probability = negative_count / valid_count if valid_count > 0 else 0
        
        return probability
    
    result_df.drop(columns=['weeknum'], inplace=True)

    # Apply the function across rows and create a new column 'Probability of Upside'
    result_df['Upside Prob.'] = result_df.apply(calculate_probability, axis = 1)

    value = result_df.loc[1, 'Upside Prob.']
    print(value)
    if value > 0.59:
        print("maior")
        if 1 in result_df.index:
            print("yes")
            mask = result_df.loc[1] < 0.1
            columns_to_drop = mask[mask].index
            result_df = result_df.drop(columns = columns_to_drop)
            try:
                result_df = result_df.drop(columns = '2012-2013')
            except:
                pass
            
            result_df['Avg Change'] = result_df.drop(columns = ['Upside Prob.']).mean(axis=1)
            change = result_df.loc[1, 'Avg Change']
  
            # Keep only the last column and rename it
            final_df = result_df[['Avg Change']]
            final_df.reset_index(inplace = True)
        
            # Create a figure and axes for the table
            largura = 1.7
            altura = 0.8
            fig, ax = plt.subplots(figsize = (largura, altura))
            
            # Create a color array for the table background (separate rows)
            colors = [['whitesmoke' for _ in range(final_df.shape[1])] for _ in range(final_df.shape[0])]
        
            # Create a table instance
            table = ax.table(cellText = final_df.values, colLabels = final_df.columns, loc = 'center', cellColours =colors,)
            
         #   #adjust column size
            table.auto_set_column_width(col  = list(range(len(final_df.columns))))
                
           # Set font size
            font_size = 10
            for (i, j), cell in table.get_celld().items():
                cell.set_fontsize(font_size)
                cell.set_edgecolor('none')  # Remove borders
                cell.set_text_props(ha = 'center', va = 'center', color = 'grey') 
                cell.set_facecolor('whitesmoke')
        
           # # Adjust layout and hide axes
            ax.axis('off')
                
            # Save the figure as an image
            final_df.loc[0, 'Avg Change'] = latest_price
            final_df.loc[len(final_df), 'Avg Change'] = probability
            
            return final_df
        
    elif value < 0.61:
        print("menor")
        final_df = pandas.DataFrame()
        return final_df
    
def f8b_8w_preparing_summarytables_probabilities_no_perc(name, df):
    global df_concat_pxchange_noperc_8w
    try:
        df_transposed = df.transpose()       
        df_transposed.reset_index(inplace = True)  
        df_transposed.iloc[1,0] = name      
        df_dropped = df_transposed.drop(index = 0)
        df_concat_pxchange_noperc_8w = pandas.concat([df_concat_pxchange_noperc_8w, df_dropped])
        return df_concat_pxchange_noperc_8w
    except:
        return df_concat_pxchange_noperc_8w

def f8c_8w_plotting_summarytables_probabilities_no_perc(df_concat_pxchange_noperc):
    #rename all columns to the right names
    df_concat_pxchange_noperc.columns = ['Prices - Seasonal Price Change','Current Price', 'Upside potential', 'Upside Prob.']
    
    #creating column with potential price
    df_concat_pxchange_noperc['Upside $/ton'] = (df_concat_pxchange_noperc['Current Price'] * df_concat_pxchange_noperc['Upside potential'])+df_concat_pxchange_noperc['Current Price']

    #reorder by 8 weeks
    df_concat_pxchange_noperc.sort_values(by = 'Upside potential', ascending = False, inplace = True)

    #cleaning region names
    replace_dict = {'Wkly': '',
                    'Granular Urea': 'Gran',
                    'Prilled Urea': 'Prill',
                    'FOB': 'fob',
                    'FCA': 'fca',
                    'CFR': 'cfr'}
    
    df_concat_pxchange_noperc['Prices - Seasonal Price Change'] = df_concat_pxchange_noperc['Prices - Seasonal Price Change'].replace(replace_dict, regex=True)
    
    #formating numbers
    df_concat_pxchange_noperc[['Current Price', 'Upside $/ton']] = df_concat_pxchange_noperc[['Current Price', 'Upside $/ton']].round(1)
    
    #formatting rows as percentages
    df_concat_pxchange_noperc[['Upside Prob.', 'Upside potential']] = df_concat_pxchange_noperc[['Upside Prob.', 'Upside potential']].apply(lambda x: x.map(lambda y: f"{y:.0%}"))
    
    #removing useless values
    df_concat_pxchange_noperc = df_concat_pxchange_noperc.drop_duplicates(subset=['Prices - Seasonal Price Change'], keep='first')
    
    #Renaming first row
    df_concat_pxchange_noperc = df_concat_pxchange_noperc.rename(columns={'Prices - Seasonal Price Change': 'Region'})
    
    #reordering the columns
    df_concat_pxchange_noperc.insert(2, 'Upside Prob.', df_concat_pxchange_noperc.pop('Upside Prob.'))
    
    df_concat_pxchange_noperc.rename(columns={'Region': 'Next 8 weeks - Region'}, inplace=True)

    #create figue
    fig, ax = plt.subplots(figsize = (1.7, 0.8))
    
    # Create a color array for the table background (separate rows)
    colors = [['whitesmoke' for _ in range(df_concat_pxchange_noperc.shape[1])] for _ in range(df_concat_pxchange_noperc.shape[0])]

    # Create a table instance
    table = ax.table(cellText = df_concat_pxchange_noperc.values, colLabels = df_concat_pxchange_noperc.columns, loc = 'center', cellColours =colors,)
    
    #adjust column size
    table.auto_set_column_width(col  = list(range(len(df_concat_pxchange_noperc.columns))))
        
    #Set font size
    font_size = 10
    for (i, j), cell in table.get_celld().items():
        cell.set_fontsize(font_size)
        cell.set_edgecolor('none')  # Remove borders
        cell.set_text_props(ha = 'left', va = 'center', color = 'grey') 
        cell.set_facecolor('whitesmoke')

    #Adjust layout and hide axes
    ax.axis('off')
       
    # Save the figure as an image
    plt.savefig(working_dir + "//probabilities_no_perc//8weeks_upside_prices.jpg", dpi = 600, pad_inches = 0, bbox_inches = 'tight')
    
    return df_concat_pxchange_noperc

def f8_12w_plotting_tables_probabilities_no_perc(name, df, number_of_weeks, weeksnumbername):
    global final_df
    global probability
  #  print(name)
    db_pivot = pandas.pivot_table(df, 
                                values = 'value', 
                                index = ['assessDate'],
                                columns = ['bate'], 
                                aggfunc = numpy.mean) 

    db_pivot.reset_index(inplace = True)
    
    db_pivot['assessDate'] = pandas.to_datetime(db_pivot['assessDate'])
    db_pivot['year'] = db_pivot['assessDate'].dt.year
    db_pivot['month'] = db_pivot['assessDate'].dt.month
    
    db_pivot['fertz_year'] = db_pivot.apply(calculate_crop_year, axis=1)
    
    db_pivot['weeknum'] = db_pivot['assessDate'].apply(calculate_custom_weeknum)
    
    db_pivot['c'] = (db_pivot['h'] + db_pivot['l'])/2
    
    db_pivot_b = pandas.pivot_table(db_pivot, 
                                values = 'c', 
                                index = ['weeknum'],
                                columns = ['fertz_year'], 
                                aggfunc = numpy.mean)
    try:
        db_pivot_b.drop(columns = ['2022-2023', '2021-2022'], inplace = True)
    except:
        pass
    
    # Select all columns except '2024-2025' for forward filling
    columns_to_fill = db_pivot_b.columns.difference(['2025-2026'])
    
    # Apply forward fill only on selected columns
    db_pivot_b[columns_to_fill] = db_pivot_b[columns_to_fill].fillna(method='ffill')
    
    db_pivot_b.to_csv(working_dir + "//probabilities//csvs//" + name + ".csv", index = True)
    
    # Get today's date
    today = datetime.datetime.today()
    
    # Define the custom start of the "week year" as June 1 of the current year
    week_year_start = pandas.Timestamp(year=today.year, month=6, day=1)
    
    # Adjust if today's date is before June 1, by setting the start to June 1 of the previous year
    if today < week_year_start:
        week_year_start = week_year_start.replace(year=today.year - 1)
    
    # Calculate the current custom week number
    current_week_number = ((today - week_year_start).days // 7) +1
    
    # Adding 4 weeks to this current week number as per your example
    date_W = current_week_number + number_of_weeks

    filter_values = [current_week_number, date_W]
   
    db_pivot_b.reset_index(inplace = True)

    filtered_df = db_pivot_b[db_pivot_b['weeknum'].isin(filter_values)]
    
    filtered_df.reset_index(inplace = True)
    filtered_df.drop(columns=['index'], inplace=True)
  
    latest_price = filtered_df.loc[1, '2025-2026']
    
    # Subtracting all rows from the first row
    first_row = filtered_df.iloc[0]  # Get the first row
    
    result_df = (filtered_df / first_row)-1  # Subtract the first row from all rows
    
    # Function to count negative numbers and valid columns
    def calculate_probability(row):
        global probability
        # Count negative numbers in the row
        negative_count = (row > 0).sum()
        
        # Count the number of valid (non-null) numbers in the row
        valid_count = 10
        
        # Calculate the probability, avoiding division by zero
        probability = negative_count / valid_count if valid_count > 0 else 0
        
        return probability
    
    result_df.drop(columns=['weeknum'], inplace=True)

    # Apply the function across rows and create a new column 'Probability of Upside'
    result_df['Upside Prob.'] = result_df.apply(calculate_probability, axis = 1)

    value = result_df.loc[1, 'Upside Prob.']
    print(value)
    if value > 0.59:
        print("maior")
        if 1 in result_df.index:
            print("yes")
            mask = result_df.loc[1] < 0.1
            columns_to_drop = mask[mask].index
            result_df = result_df.drop(columns = columns_to_drop)
            try:
                result_df = result_df.drop(columns = '2012-2013')
            except:
                pass
            
            result_df['Avg Change'] = result_df.drop(columns = ['Upside Prob.']).mean(axis=1)
            change = result_df.loc[1, 'Avg Change']
  
            # Keep only the last column and rename it
            final_df = result_df[['Avg Change']]
            final_df.reset_index(inplace = True)
        
            # Create a figure and axes for the table
            largura = 1.7
            altura = 0.8
            fig, ax = plt.subplots(figsize = (largura, altura))
            
            # Create a color array for the table background (separate rows)
            colors = [['whitesmoke' for _ in range(final_df.shape[1])] for _ in range(final_df.shape[0])]
        
            # Create a table instance
            table = ax.table(cellText = final_df.values, colLabels = final_df.columns, loc = 'center', cellColours =colors,)
            
         #   #adjust column size
            table.auto_set_column_width(col  = list(range(len(final_df.columns))))
                
           # Set font size
            font_size = 10
            for (i, j), cell in table.get_celld().items():
                cell.set_fontsize(font_size)
                cell.set_edgecolor('none')  # Remove borders
                cell.set_text_props(ha = 'center', va = 'center', color = 'grey') 
                cell.set_facecolor('whitesmoke')
        
           # # Adjust layout and hide axes
            ax.axis('off')
                
            # Save the figure as an image
            final_df.loc[0, 'Avg Change'] = latest_price
            final_df.loc[len(final_df), 'Avg Change'] = probability
            
            return final_df
        
    elif value < 0.61:
        print("menor")
        final_df = pandas.DataFrame()
        return final_df
    
def f8b_12w_preparing_summarytables_probabilities_no_perc(name, df):
    global df_concat_pxchange_noperc_12w
    try:
        df_transposed = df.transpose()       
        df_transposed.reset_index(inplace = True)  
        df_transposed.iloc[1,0] = name      
        df_dropped = df_transposed.drop(index = 0)
        df_concat_pxchange_noperc_12w = pandas.concat([df_concat_pxchange_noperc_12w, df_dropped])
        return df_concat_pxchange_noperc_12w
    except:
        return df_concat_pxchange_noperc_12w

def f8c_12w_plotting_summarytables_probabilities_no_perc(df_concat_pxchange_noperc):
    #rename all columns to the right names
    df_concat_pxchange_noperc.columns = ['Prices - Seasonal Price Change','Current Price', 'Upside potential', 'Upside Prob.']
    
    #creating column with potential price
    df_concat_pxchange_noperc['Upside $/ton'] = (df_concat_pxchange_noperc['Current Price'] * df_concat_pxchange_noperc['Upside potential'])+df_concat_pxchange_noperc['Current Price']

    #reorder by 8 weeks
    df_concat_pxchange_noperc.sort_values(by = 'Upside potential', ascending = False, inplace = True)

    #cleaning region names
    replace_dict = {'Wkly': '',
                    'Granular Urea': 'Gran',
                    'Prilled Urea': 'Prill',
                    'FOB': 'fob',
                    'FCA': 'fca',
                    'CFR': 'cfr'}
    
    df_concat_pxchange_noperc['Prices - Seasonal Price Change'] = df_concat_pxchange_noperc['Prices - Seasonal Price Change'].replace(replace_dict, regex=True)
    
    #formating numbers
    df_concat_pxchange_noperc[['Current Price', 'Upside $/ton']] = df_concat_pxchange_noperc[['Current Price', 'Upside $/ton']].round(1)
    
    #formatting rows as percentages
    df_concat_pxchange_noperc[['Upside Prob.', 'Upside potential']] = df_concat_pxchange_noperc[['Upside Prob.', 'Upside potential']].apply(lambda x: x.map(lambda y: f"{y:.0%}"))
    
    #removing useless values
    df_concat_pxchange_noperc = df_concat_pxchange_noperc.drop_duplicates(subset=['Prices - Seasonal Price Change'], keep='first')
    
    #Renaming first row
    df_concat_pxchange_noperc = df_concat_pxchange_noperc.rename(columns={'Prices - Seasonal Price Change': 'Region'})
    
    #reordering the columns
    df_concat_pxchange_noperc.insert(2, 'Upside Prob.', df_concat_pxchange_noperc.pop('Upside Prob.'))
    df_concat_pxchange_noperc.rename(columns={'Region': 'Next 12 weeks - Region'}, inplace=True)

    #create figue
    fig, ax = plt.subplots(figsize = (1.7, 0.8))
    
    # Create a color array for the table background (separate rows)
    colors = [['whitesmoke' for _ in range(df_concat_pxchange_noperc.shape[1])] for _ in range(df_concat_pxchange_noperc.shape[0])]

    # Create a table instance
    table = ax.table(cellText = df_concat_pxchange_noperc.values, colLabels = df_concat_pxchange_noperc.columns, loc = 'center', cellColours =colors,)

    #adjust column size
    table.auto_set_column_width(col = list(range(len(df_concat_pxchange_noperc.columns))))
        
    #Set font size
    font_size = 10
    for (i, j), cell in table.get_celld().items():
        cell.set_fontsize(font_size)
        cell.set_edgecolor('none')  # Remove borders
        cell.set_text_props(ha = 'left', va = 'center', color = 'grey') 
        cell.set_facecolor('whitesmoke')

    #Adjust layout and hide axes
    ax.axis('off')
       
    # Save the figure as an image
    plt.savefig(working_dir + "//probabilities_no_perc//12weeks_upside_prices.jpg", dpi = 600, pad_inches = 0, bbox_inches = 'tight')
    
    return df_concat_pxchange_noperc

def f9_plotting_tables_probabilities_no_perc_downs(name, df, number_of_weeks, weeksnumbername):
    global final_df_downside
    db_pivot = pandas.pivot_table(df, 
                                values = 'value', 
                                index = ['assessDate'],
                                columns = ['bate'], 
                                aggfunc = numpy.mean) 

    db_pivot.reset_index(inplace = True)
    
    db_pivot['assessDate'] = pandas.to_datetime(db_pivot['assessDate'])
    db_pivot['year'] = db_pivot['assessDate'].dt.year
    db_pivot['month'] = db_pivot['assessDate'].dt.month
    
    db_pivot['fertz_year'] = db_pivot.apply(calculate_crop_year, axis=1)
    
    db_pivot['weeknum'] = db_pivot['assessDate'].apply(calculate_custom_weeknum)
    
    db_pivot['c'] = (db_pivot['h'] + db_pivot['l'])/2
    
    db_pivot_b = pandas.pivot_table(db_pivot, 
                                values = 'c', 
                                index = ['weeknum'],
                                columns = ['fertz_year'], 
                                aggfunc = numpy.mean)
    try:
        db_pivot_b.drop(columns = ['2022-2023', '2021-2022'], inplace = True)
    except:
        pass
    
    # Select all columns except '2025-2026' for forward filling
    columns_to_fill = db_pivot_b.columns.difference(['2025-2026'])
    
    # Apply forward fill only on selected columns
    db_pivot_b[columns_to_fill] = db_pivot_b[columns_to_fill].fillna(method='ffill')
    
    db_pivot_b.to_csv(working_dir + "//probabilities//csvs//" + name + ".csv", index = True)
    
    # Get today's date
    today = datetime.datetime.today()
    
    # Define the custom start of the "week year" as June 1 of the current year
    week_year_start = pandas.Timestamp(year=today.year, month=6, day=1)
    
    # Adjust if today's date is before June 1, by setting the start to June 1 of the previous year
    if today < week_year_start:
        week_year_start = week_year_start.replace(year=today.year - 1)
    
    # Calculate the current custom week number
    current_week_number = ((today - week_year_start).days // 7)+1
    
    # Adding 4 weeks to this current week number as per your example

    date_8W = current_week_number + number_of_weeks

    filter_values = [current_week_number, date_8W]
   
    db_pivot_b.reset_index(inplace = True)

    filtered_df = db_pivot_b[db_pivot_b['weeknum'].isin(filter_values)]
    
    filtered_df.reset_index(inplace = True)
    filtered_df.drop(columns=['index'], inplace=True)
   # print(filtered_df)
    
  #  print(filtered_df.index)
    latest_price = filtered_df.loc[0, '2025-2026']
  #  print(latest_price)
    # Subtracting all rows from the first row
    first_row = filtered_df.iloc[0]  # Get the first row
    result_df = (filtered_df / first_row) -1 # Subtract the first row from all rows

    # Function to count negative numbers and valid columns
    def calculate_probability(row):
        global probability
        # Count negative numbers in the row
        negative_count = (row > 0).sum()
        
        # Count the number of valid (non-null) numbers in the row
        valid_count = 10
        
        # Calculate the probability, avoiding division by zero
        probability = negative_count / valid_count if valid_count > 0 else 0
        
        return probability
    
    result_df.drop(columns=['weeknum'], inplace=True)

    # Apply the function across rows and create a new column 'Probability of Upside'
    result_df['Downside Prob.'] = result_df.apply(calculate_probability, axis = 1)
    
    value = result_df.loc[1, 'Downside Prob.']
    
   # print(value)
    if value < 0.5:
        print("menor")
       # print(result_df)
        if 1 in result_df.index:
            print("yes")
            mask = result_df.loc[1] < 0.1
            columns_to_drop = mask[mask].index
            result_df = result_df.drop(columns = columns_to_drop)
            
            result_df['Avg Change'] = result_df.drop(columns = ['Downside Prob.']).mean(axis=1)
            try:
                result_df = result_df.drop(columns = '2012-2013')
            except:
                pass
            change = result_df.loc[1, 'Avg Change']
            
            # Format the final column as percentage
            result_df['Downside Prob.'] = result_df['Downside Prob.'].apply(lambda x: f"{x:.0%}")
        
            # Keep only the last column and rename it
            final_df = result_df[['Avg Change']]
            final_df.reset_index(inplace = True)
        
            # Create a figure and axes for the table
            largura = 1.7
            altura = 0.8
            fig, ax = plt.subplots(figsize=(largura, altura))
            
            # Create a color array for the table background (separate rows)
            colors = [['whitesmoke' for _ in range(final_df.shape[1])] for _ in range(final_df.shape[0])]
        
            # Create a table instance
            table = ax.table(cellText = final_df.values, colLabels = final_df.columns, loc = 'center', cellColours =colors,)
            
         #   #adjust column size
            table.auto_set_column_width(col  = list(range(len(final_df.columns))))
                
           # Set font size
            font_size = 10
            for (i, j), cell in table.get_celld().items():
                cell.set_fontsize(font_size)
                cell.set_edgecolor('none')  # Remove borders
                cell.set_text_props(ha = 'center', va = 'center', color = 'grey') 
                cell.set_facecolor('whitesmoke')
        
           # # Adjust layout and hide axes
            ax.axis('off')
                
            # Save the figure as an image
         #   plt.savefig(working_dir + "//probabilities_no_perc//down_" + name + ".jpg", dpi = 600, pad_inches = 0,bbox_inches = 'tight', transparent = True)
            final_df.loc[0, 'Avg Change'] = latest_price
            final_df_downside = final_df
            final_df.loc[len(final_df), 'Avg Change'] = probability
            
            return final_df_downside
        
    elif value > 0.51:
        print("maior")
        final_df_downside = pandas.DataFrame()
        return final_df_downside

def f9b_preparing_summarytables_probabilities_no_perc_downs(name, df):
    global df_concat_pxchange_noperc_downside
    try:
    #    print(df_concat_pxchange_noperc_downside)
        df_transposed = df.transpose() 
      
        df_transposed.reset_index(inplace = True)
 
      
        df_transposed.iloc[1,0] = name
        
        df_dropped = df_transposed.drop(index = 0)
       
        df_concat_pxchange_noperc_downside = pandas.concat([df_concat_pxchange_noperc_downside, df_dropped])

        return df_concat_pxchange_noperc_downside
    
    except:
        return df_concat_pxchange_noperc_downside

def f9c_plotting_summarytables_probabilities_no_perc_downs(df_concat_pxchange_noperc):    
    #rename all columns to the right names
    df_concat_pxchange_noperc.columns = ['Prices - Seasonal Price Change','Current Price', 'Downside potential','Downside prob.']
    
    df_concat_pxchange_noperc['Downside prob.'] = 1-df_concat_pxchange_noperc['Downside prob.'] 
    
    #creating column with potential price
    df_concat_pxchange_noperc['Downside $/ton'] = df_concat_pxchange_noperc['Current Price'] * ((1-df_concat_pxchange_noperc['Downside potential']))
 
    #reorder by 8 weeks
    df_concat_pxchange_noperc.sort_values(by = 'Downside potential', ascending = False, inplace = True)
    
    replace_dict = {'Wkly': '',
                    'Granular Urea': 'Gran',
                    'Prilled Urea': 'Prill',
                    'FOB': 'fob',
                    'FCA': 'fca',
                    'CFR': 'cfr'}
    
    df_concat_pxchange_noperc['Prices - Seasonal Price Change'] = df_concat_pxchange_noperc['Prices - Seasonal Price Change'].replace(replace_dict, regex=True)

    df_concat_pxchange_noperc['Current Price'] = df_concat_pxchange_noperc['Current Price'].round(1) 
    
    df_concat_pxchange_noperc = df_concat_pxchange_noperc.drop_duplicates(subset=['Prices - Seasonal Price Change'], keep='first')
 
    df_concat_pxchange_noperc[['Downside prob.', 'Downside potential']] = df_concat_pxchange_noperc[['Downside prob.', 'Downside potential']].apply(lambda x: x.map(lambda y: f"{y:.0%}"))
    
    df_concat_pxchange_noperc = df_concat_pxchange_noperc.rename(columns={'Prices - Seasonal Price Change': 'Region'})
 
    df_concat_pxchange_noperc = df_concat_pxchange_noperc.dropna(subset=['Current Price'])
    
    df_concat_pxchange_noperc = df_concat_pxchange_noperc.dropna(subset=['Downside potential'])
    
    df_concat_pxchange_noperc = df_concat_pxchange_noperc.dropna(subset=['Downside $/ton'])
    
    df_concat_pxchange_noperc['Downside $/ton'] = df_concat_pxchange_noperc['Downside $/ton'].round(1)
    
    #reordering the columns
    df_concat_pxchange_noperc.insert(2, 'Downside prob.', df_concat_pxchange_noperc.pop('Downside prob.'))
    
    df_concat_pxchange_noperc.rename(columns={'Region': 'Next 4 weeks - Region'}, inplace=True)
    
    #create figue
    fig, ax = plt.subplots(figsize = (1.7, 0.8))
    
    # Create a color array for the table background (separate rows)
    colors = [['whitesmoke' for _ in range(df_concat_pxchange_noperc.shape[1])] for _ in range(df_concat_pxchange_noperc.shape[0])]

    # Create a table instance
    table = ax.table(cellText = df_concat_pxchange_noperc.values, colLabels = df_concat_pxchange_noperc.columns, loc = 'center', cellColours =colors,)
 
    #adjust column size
    table.auto_set_column_width(col  = list(range(len(df_concat_pxchange_noperc.columns))))
        
    #Set font size
    font_size = 10
    for (i, j), cell in table.get_celld().items():
        cell.set_fontsize(font_size)
        cell.set_edgecolor('none')  # Remove borders
        cell.set_text_props(ha = 'left', va = 'center', color = 'grey') 
        cell.set_facecolor('whitesmoke')

   # # Adjust layout and hide axes
    ax.axis('off')
        
    # Save the figure as an image
    plt.savefig(working_dir + "//probabilities_no_perc//4weeks_downs_prices.jpg", dpi = 600, pad_inches = 0, bbox_inches = 'tight')
    
    return df_concat_pxchange_noperc

def f9_8w_plotting_tables_probabilities_no_perc_downs(name, df, number_of_weeks, weeksnumbername):
    global final_df_downside
    db_pivot = pandas.pivot_table(df, 
                                values = 'value', 
                                index = ['assessDate'],
                                columns = ['bate'], 
                                aggfunc = numpy.mean) 

    db_pivot.reset_index(inplace = True)
    
    db_pivot['assessDate'] = pandas.to_datetime(db_pivot['assessDate'])
    db_pivot['year'] = db_pivot['assessDate'].dt.year
    db_pivot['month'] = db_pivot['assessDate'].dt.month
    
    db_pivot['fertz_year'] = db_pivot.apply(calculate_crop_year, axis=1)
    
    db_pivot['weeknum'] = db_pivot['assessDate'].apply(calculate_custom_weeknum)
    
    db_pivot['c'] = (db_pivot['h'] + db_pivot['l'])/2
    
    db_pivot_b = pandas.pivot_table(db_pivot, 
                                values = 'c', 
                                index = ['weeknum'],
                                columns = ['fertz_year'], 
                                aggfunc = numpy.mean)
    try:
        db_pivot_b.drop(columns = ['2022-2023', '2021-2022'], inplace = True)
    except:
        pass
    
    # Select all columns except '2025-2026' for forward filling
    columns_to_fill = db_pivot_b.columns.difference(['2025-2026'])
    
    # Apply forward fill only on selected columns
    db_pivot_b[columns_to_fill] = db_pivot_b[columns_to_fill].fillna(method='ffill')
    
    db_pivot_b.to_csv(working_dir + "//probabilities//csvs//" + name + ".csv", index = True)
    
    # Get today's date
    today = datetime.datetime.today()
    
    # Define the custom start of the "week year" as June 1 of the current year
    week_year_start = pandas.Timestamp(year=today.year, month=6, day=1)
    
    # Adjust if today's date is before June 1, by setting the start to June 1 of the previous year
    if today < week_year_start:
        week_year_start = week_year_start.replace(year=today.year - 1)
    
    # Calculate the current custom week number
    current_week_number = ((today - week_year_start).days // 7)+1
    
    # Adding 4 weeks to this current week number as per your example

    date_8W = current_week_number + number_of_weeks

    filter_values = [current_week_number, date_8W]
   
    db_pivot_b.reset_index(inplace = True)

    filtered_df = db_pivot_b[db_pivot_b['weeknum'].isin(filter_values)]
    
    filtered_df.reset_index(inplace = True)
    filtered_df.drop(columns=['index'], inplace=True)
   # print(filtered_df)
    
  #  print(filtered_df.index)
    latest_price = filtered_df.loc[0, '2025-2026']
  #  print(latest_price)
    # Subtracting all rows from the first row
    first_row = filtered_df.iloc[0]  # Get the first row
    result_df = (filtered_df / first_row) -1 # Subtract the first row from all rows

    # Function to count negative numbers and valid columns
    def calculate_probability(row):
        global probability
        # Count negative numbers in the row
        negative_count = (row > 0).sum()
        
        # Count the number of valid (non-null) numbers in the row
        valid_count = 10
        
        # Calculate the probability, avoiding division by zero
        probability = negative_count / valid_count if valid_count > 0 else 0
        
        return probability
    
    result_df.drop(columns=['weeknum'], inplace=True)

    # Apply the function across rows and create a new column 'Probability of Upside'
    result_df['Downside Prob.'] = result_df.apply(calculate_probability, axis = 1)
    
    value = result_df.loc[1, 'Downside Prob.']
    
   # print(value)
    if value < 0.5:
        print("menor")
       # print(result_df)
        if 1 in result_df.index:
            print("yes")
            mask = result_df.loc[1] < 0.1
            columns_to_drop = mask[mask].index
            result_df = result_df.drop(columns = columns_to_drop)
            
            result_df['Avg Change'] = result_df.drop(columns = ['Downside Prob.']).mean(axis=1)
            try:
                result_df = result_df.drop(columns = '2012-2013')
            except:
                pass
            change = result_df.loc[1, 'Avg Change']
            
            # Format the final column as percentage
            result_df['Downside Prob.'] = result_df['Downside Prob.'].apply(lambda x: f"{x:.0%}")
        
            # Keep only the last column and rename it
            final_df = result_df[['Avg Change']]
            final_df.reset_index(inplace = True)
        
            # Create a figure and axes for the table
            largura = 1.7
            altura = 0.8
            fig, ax = plt.subplots(figsize=(largura, altura))
            
            # Create a color array for the table background (separate rows)
            colors = [['whitesmoke' for _ in range(final_df.shape[1])] for _ in range(final_df.shape[0])]
        
            # Create a table instance
            table = ax.table(cellText = final_df.values, colLabels = final_df.columns, loc = 'center', cellColours =colors,)
            
         #   #adjust column size
            table.auto_set_column_width(col  = list(range(len(final_df.columns))))
                
           # Set font size
            font_size = 10
            for (i, j), cell in table.get_celld().items():
                cell.set_fontsize(font_size)
                cell.set_edgecolor('none')  # Remove borders
                cell.set_text_props(ha = 'center', va = 'center', color = 'grey') 
                cell.set_facecolor('whitesmoke')
        
           # # Adjust layout and hide axes
            ax.axis('off')
                
            # Save the figure as an image
         #   plt.savefig(working_dir + "//probabilities_no_perc//down_" + name + ".jpg", dpi = 600, pad_inches = 0,bbox_inches = 'tight', transparent = True)
            final_df.loc[0, 'Avg Change'] = latest_price
            final_df_downside = final_df
            final_df.loc[len(final_df), 'Avg Change'] = probability
            
            return final_df_downside
        
    elif value > 0.51:
        print("maior")
        final_df_downside = pandas.DataFrame()
        return final_df_downside

def f9b_8w_preparing_summarytables_probabilities_no_perc_downs(name, df):
    global df_concat_pxchange_noperc_downside_8w
    try:
    #    print(df_concat_pxchange_noperc_downside)
        df_transposed = df.transpose() 
      
        df_transposed.reset_index(inplace = True)
 
      
        df_transposed.iloc[1,0] = name
        
        df_dropped = df_transposed.drop(index = 0)
       
        df_concat_pxchange_noperc_downside_8w = pandas.concat([df_concat_pxchange_noperc_downside_8w, df_dropped])

        return df_concat_pxchange_noperc_downside_8w
    
    except:
        return df_concat_pxchange_noperc_downside_8w

def f9c_8w_plotting_summarytables_probabilities_no_perc_downs(df_concat_pxchange_noperc):    
    #rename all columns to the right names
    df_concat_pxchange_noperc.columns = ['Prices - Seasonal Price Change','Current Price', 'Downside potential','Downside prob.']
    
    df_concat_pxchange_noperc['Downside prob.'] = 1-df_concat_pxchange_noperc['Downside prob.'] 
    
    #creating column with potential price
    df_concat_pxchange_noperc['Downside $/ton'] = df_concat_pxchange_noperc['Current Price'] * ((1-df_concat_pxchange_noperc['Downside potential']))
 
    #reorder by 8 weeks
    df_concat_pxchange_noperc.sort_values(by = 'Downside potential', ascending = False, inplace = True)
    
    replace_dict = {'Wkly': '',
                    'Granular Urea': 'Gran',
                    'Prilled Urea': 'Prill',
                    'FOB': 'fob',
                    'FCA': 'fca',
                    'CFR': 'cfr'}
    
    df_concat_pxchange_noperc['Prices - Seasonal Price Change'] = df_concat_pxchange_noperc['Prices - Seasonal Price Change'].replace(replace_dict, regex=True)

    df_concat_pxchange_noperc['Current Price'] = df_concat_pxchange_noperc['Current Price'].round(1) 
    
    df_concat_pxchange_noperc = df_concat_pxchange_noperc.drop_duplicates(subset=['Prices - Seasonal Price Change'], keep='first')
 
    df_concat_pxchange_noperc[['Downside prob.', 'Downside potential']] = df_concat_pxchange_noperc[['Downside prob.', 'Downside potential']].apply(lambda x: x.map(lambda y: f"{y:.0%}"))
    
    df_concat_pxchange_noperc = df_concat_pxchange_noperc.rename(columns={'Prices - Seasonal Price Change': 'Region'})
 
    df_concat_pxchange_noperc = df_concat_pxchange_noperc.dropna(subset=['Current Price'])
    
    df_concat_pxchange_noperc = df_concat_pxchange_noperc.dropna(subset=['Downside potential'])
    
    df_concat_pxchange_noperc = df_concat_pxchange_noperc.dropna(subset=['Downside $/ton'])
    
    df_concat_pxchange_noperc['Downside $/ton'] = df_concat_pxchange_noperc['Downside $/ton'].round(1)
    
    df_concat_pxchange_noperc.rename(columns={'Region': 'Next 8 weeks - Region'}, inplace=True)
    
    #reordering the columns
    df_concat_pxchange_noperc.insert(2, 'Downside prob.', df_concat_pxchange_noperc.pop('Downside prob.'))
    
    #create figue
    fig, ax = plt.subplots(figsize = (1.7, 0.8))
    
    # Create a color array for the table background (separate rows)
    colors = [['whitesmoke' for _ in range(df_concat_pxchange_noperc.shape[1])] for _ in range(df_concat_pxchange_noperc.shape[0])]

    # Create a table instance
    table = ax.table(cellText = df_concat_pxchange_noperc.values, colLabels = df_concat_pxchange_noperc.columns, loc = 'center', cellColours =colors,)
 
    #adjust column size
    table.auto_set_column_width(col  = list(range(len(df_concat_pxchange_noperc.columns))))
        
    #Set font size
    font_size = 10
    for (i, j), cell in table.get_celld().items():
        cell.set_fontsize(font_size)
        cell.set_edgecolor('none')  # Remove borders
        cell.set_text_props(ha = 'left', va = 'center', color = 'grey') 
        cell.set_facecolor('whitesmoke')

   # # Adjust layout and hide axes
    ax.axis('off')
        
    # Save the figure as an image
    plt.savefig(working_dir + "//probabilities_no_perc//8weeks_downs_prices.jpg", dpi = 600, pad_inches = 0, bbox_inches = 'tight')
    
    return df_concat_pxchange_noperc

def f9_12w_plotting_tables_probabilities_no_perc_downs(name, df, number_of_weeks, weeksnumbername):
    global final_df_downside
    db_pivot = pandas.pivot_table(df, 
                                values = 'value', 
                                index = ['assessDate'],
                                columns = ['bate'], 
                                aggfunc = numpy.mean) 

    db_pivot.reset_index(inplace = True)
    
    db_pivot['assessDate'] = pandas.to_datetime(db_pivot['assessDate'])
    db_pivot['year'] = db_pivot['assessDate'].dt.year
    db_pivot['month'] = db_pivot['assessDate'].dt.month
    
    db_pivot['fertz_year'] = db_pivot.apply(calculate_crop_year, axis=1)
    
    db_pivot['weeknum'] = db_pivot['assessDate'].apply(calculate_custom_weeknum)
    
    db_pivot['c'] = (db_pivot['h'] + db_pivot['l'])/2
    
    db_pivot_b = pandas.pivot_table(db_pivot, 
                                values = 'c', 
                                index = ['weeknum'],
                                columns = ['fertz_year'], 
                                aggfunc = numpy.mean)
    try:
        db_pivot_b.drop(columns = ['2022-2023', '2021-2022'], inplace = True)
    except:
        pass
    
    # Select all columns except '2025-2026' for forward filling
    columns_to_fill = db_pivot_b.columns.difference(['2025-2026'])
    
    # Apply forward fill only on selected columns
    db_pivot_b[columns_to_fill] = db_pivot_b[columns_to_fill].fillna(method='ffill')
    
    db_pivot_b.to_csv(working_dir + "//probabilities//csvs//" + name + ".csv", index = True)
    
    # Get today's date
    today = datetime.datetime.today()
    
    # Define the custom start of the "week year" as June 1 of the current year
    week_year_start = pandas.Timestamp(year=today.year, month=6, day=1)
    
    # Adjust if today's date is before June 1, by setting the start to June 1 of the previous year
    if today < week_year_start:
        week_year_start = week_year_start.replace(year=today.year - 1)
    
    # Calculate the current custom week number
    current_week_number = ((today - week_year_start).days // 7) +1
    
    # Adding 4 weeks to this current week number as per your example

    date_8W = current_week_number + number_of_weeks

    filter_values = [current_week_number, date_8W]
   
    db_pivot_b.reset_index(inplace = True)

    filtered_df = db_pivot_b[db_pivot_b['weeknum'].isin(filter_values)]
    
    filtered_df.reset_index(inplace = True)
    filtered_df.drop(columns=['index'], inplace=True)
   # print(filtered_df)
    
  #  print(filtered_df.index)
    latest_price = filtered_df.loc[0, '2025-2026']
  #  print(latest_price)
    # Subtracting all rows from the first row
    first_row = filtered_df.iloc[0]  # Get the first row
    result_df = (filtered_df / first_row) -1 # Subtract the first row from all rows

    # Function to count negative numbers and valid columns
    def calculate_probability(row):
        global probability
        # Count negative numbers in the row
        negative_count = (row > 0).sum()
        
        # Count the number of valid (non-null) numbers in the row
        valid_count = 10
        
        # Calculate the probability, avoiding division by zero
        probability = negative_count / valid_count if valid_count > 0 else 0
        
        return probability
    
    result_df.drop(columns=['weeknum'], inplace=True)

    # Apply the function across rows and create a new column 'Probability of Upside'
    result_df['Downside Prob.'] = result_df.apply(calculate_probability, axis = 1)
    
    value = result_df.loc[1, 'Downside Prob.']
    
   # print(value)
    if value < 0.5:
        print("menor")
       # print(result_df)
        if 1 in result_df.index:
            print("yes")
            mask = result_df.loc[1] < 0.1
            columns_to_drop = mask[mask].index
            result_df = result_df.drop(columns = columns_to_drop)
            
            result_df['Avg Change'] = result_df.drop(columns = ['Downside Prob.']).mean(axis=1)
            try:
                result_df = result_df.drop(columns = '2012-2013')
            except:
                pass
            change = result_df.loc[1, 'Avg Change']
            
            # Format the final column as percentage
            result_df['Downside Prob.'] = result_df['Downside Prob.'].apply(lambda x: f"{x:.0%}")
        
            # Keep only the last column and rename it
            final_df = result_df[['Avg Change']]
            final_df.reset_index(inplace = True)
        
            # Create a figure and axes for the table
            largura = 1.7
            altura = 0.8
            fig, ax = plt.subplots(figsize=(largura, altura))
            
            # Create a color array for the table background (separate rows)
            colors = [['whitesmoke' for _ in range(final_df.shape[1])] for _ in range(final_df.shape[0])]
        
            # Create a table instance
            table = ax.table(cellText = final_df.values, colLabels = final_df.columns, loc = 'center', cellColours =colors,)
            
         #   #adjust column size
            table.auto_set_column_width(col  = list(range(len(final_df.columns))))
                
           # Set font size
            font_size = 10
            for (i, j), cell in table.get_celld().items():
                cell.set_fontsize(font_size)
                cell.set_edgecolor('none')  # Remove borders
                cell.set_text_props(ha = 'center', va = 'center', color = 'grey') 
                cell.set_facecolor('whitesmoke')
        
           # # Adjust layout and hide axes
            ax.axis('off')
                
            # Save the figure as an image
         #   plt.savefig(working_dir + "//probabilities_no_perc//down_" + name + ".jpg", dpi = 600, pad_inches = 0,bbox_inches = 'tight', transparent = True)
            final_df.loc[0, 'Avg Change'] = latest_price
            final_df_downside = final_df
            final_df.loc[len(final_df), 'Avg Change'] = probability
            
            return final_df_downside
        
    elif value > 0.51:
        print("maior")
        final_df_downside = pandas.DataFrame()
        return final_df_downside

def f9b_12w_preparing_summarytables_probabilities_no_perc_downs(name, df):
    global df_concat_pxchange_noperc_downside_12w
    try:
    #    print(df_concat_pxchange_noperc_downside)
        df_transposed = df.transpose() 
      
        df_transposed.reset_index(inplace = True)
 
        df_transposed.iloc[1,0] = name
        
        df_dropped = df_transposed.drop(index = 0)
       
        df_concat_pxchange_noperc_downside_12w = pandas.concat([df_concat_pxchange_noperc_downside_12w, df_dropped])

        return df_concat_pxchange_noperc_downside_12w
    
    except:
        return df_concat_pxchange_noperc_downside_12w

def f9c_12w_plotting_summarytables_probabilities_no_perc_downs(df_concat_pxchange_noperc):    
    #rename all columns to the right names
    df_concat_pxchange_noperc.columns = ['Prices - Seasonal Price Change','Current Price', 'Downside potential','Downside prob.']
    
    df_concat_pxchange_noperc['Downside prob.'] = 1-df_concat_pxchange_noperc['Downside prob.'] 
    
    #creating column with potential price
    df_concat_pxchange_noperc['Downside $/ton'] = df_concat_pxchange_noperc['Current Price'] * ((1-df_concat_pxchange_noperc['Downside potential']))
 
    #reorder by 8 weeks
    df_concat_pxchange_noperc.sort_values(by = 'Downside potential', ascending = False, inplace = True)
    
    replace_dict = {'Wkly': '',
                    'Granular Urea': 'Gran',
                    'Prilled Urea': 'Prill',
                    'FOB': 'fob',
                    'FCA': 'fca',
                    'CFR': 'cfr'}
    
    df_concat_pxchange_noperc['Prices - Seasonal Price Change'] = df_concat_pxchange_noperc['Prices - Seasonal Price Change'].replace(replace_dict, regex=True)

    df_concat_pxchange_noperc['Current Price'] = df_concat_pxchange_noperc['Current Price'].round(1) 
    
    df_concat_pxchange_noperc = df_concat_pxchange_noperc.drop_duplicates(subset=['Prices - Seasonal Price Change'], keep='first')
 
    df_concat_pxchange_noperc[['Downside prob.', 'Downside potential']] = df_concat_pxchange_noperc[['Downside prob.', 'Downside potential']].apply(lambda x: x.map(lambda y: f"{y:.0%}"))
    
    df_concat_pxchange_noperc = df_concat_pxchange_noperc.rename(columns={'Prices - Seasonal Price Change': 'Region'})
 
    df_concat_pxchange_noperc = df_concat_pxchange_noperc.dropna(subset=['Current Price'])
    
    df_concat_pxchange_noperc = df_concat_pxchange_noperc.dropna(subset=['Downside potential'])
    
    df_concat_pxchange_noperc = df_concat_pxchange_noperc.dropna(subset=['Downside $/ton'])
    
    df_concat_pxchange_noperc['Downside $/ton'] = df_concat_pxchange_noperc['Downside $/ton'].round(1)
    
    df_concat_pxchange_noperc.rename(columns={'Region': 'Next 12 weeks - Region'}, inplace=True)
    
    #reordering the columns
    df_concat_pxchange_noperc.insert(2, 'Downside prob.', df_concat_pxchange_noperc.pop('Downside prob.'))
    
    #create figue
    fig, ax = plt.subplots(figsize = (1.7, 0.8))
    
    # Create a color array for the table background (separate rows)
    colors = [['whitesmoke' for _ in range(df_concat_pxchange_noperc.shape[1])] for _ in range(df_concat_pxchange_noperc.shape[0])]

    # Create a table instance
    table = ax.table(cellText = df_concat_pxchange_noperc.values, colLabels = df_concat_pxchange_noperc.columns, loc = 'center', cellColours =colors,)
 
    #adjust column size
    table.auto_set_column_width(col  = list(range(len(df_concat_pxchange_noperc.columns))))
        
    #Set font size
    font_size = 10
    for (i, j), cell in table.get_celld().items():
        cell.set_fontsize(font_size)
        cell.set_edgecolor('none')  # Remove borders
        cell.set_text_props(ha = 'left', va = 'center', color = 'grey') 
        cell.set_facecolor('whitesmoke')

   # # Adjust layout and hide axes
    ax.axis('off')
        
    # Save the figure as an image
    plt.savefig(working_dir + "//probabilities_no_perc//12weeks_downs_prices.jpg", dpi = 600, pad_inches = 0, bbox_inches = 'tight')
    
    return df_concat_pxchange_noperc

def f0_printing_charts_tables():
    try:
        global df
        global ticker_list
        global df_latestprice_concat
        df_latestprice_concat = pandas.DataFrame(columns=['Name', 'Price'])
        
        #filter all tickers in the list by the ones for Prilled and Granular Urea
        filtered_complete_ticker_list = complete_ticker_list[complete_ticker_list['description'].str.contains('Prilled Urea|Granular Urea', case = False, na = False)]   
        
        #create a list with the Platts symbols for each variable
        #ticker_list = filtered_complete_ticker_list['symbol'].tolist()
        ticker_list=['FGUND04', 'FPUBA04', 'FGUMD04','FGUBC04', 'FGUBA04','FGUBB04',
                     'FGUMA04','FGUFA04','FPUBB04','FPUMA04','FGUCA04','FGUAA04',
                     'FGUCB04','FGUNA04','FGUAB04','FPUCA04', 'FGUAC04', 'FGUMB04',
                     'FPUAA04','FGUEA04','AFERD00']
        
        #interate on each symbol
        for ticker in ticker_list:
            
            #download data for each ticker
            ticker_to_download = ticker     
            try:
                #retrieve the data from platts based on ticker name and create a dataframe with it
                df = market_data_directories.get_assessments_by_symbol_historical(symbol = ticker_to_download, bate=["h", "l"], assess_date_gte = date(2013, 1, 1))       
               
                
                #converting USA Short ton to Metric tons
                if ticker_to_download == "FGUND04":
                    df['value'] = df['value'] / 0.907185
                    
                #extract the ticker name from the dataframe and parse it in a more useful format
                name_raw = complete_ticker_list.loc[complete_ticker_list['symbol'] == ticker, 'description'].values[0]
                name = name_raw.replace('$', '').replace('/mt', '').replace('/st', '').replace('.', '')
                
                #save the latest available data in csv
                df.to_csv(working_dir + "//latest_data//" + name + ".csv", index = True)
                
                #printing ticker and variable name
                print(ticker, name)
                print(df)
               # print("_____________________________________")
                #run each report
                f1_printing_charts_seasonal(name)          
                f2_printing_charts_cfr(name)            
                
                #plot tables for probabilities
                f3_plotting_tables_probabilities(name, df)
                f3b_preparing_summarytables_probabilities(name, final_df)   
                
                #plot tables for price change %
                f4_plotting_tables_price_change(name, df)
                f4b_preparing_summarytables_pricechange(name, final_df_pxchange) 
                
                #plot tables for price change in $/ton
                f5_plotting_tables_price_change_usd(name, df)
                f5b_preparing_summarytables_pricechange_usd(name, final_df_pxchange_usd) 
             
                #plot tables for price change in $/ton
            #    f8_plotting_tables_probabilities_no_perc(name, df, 4, "4_weeks")
            #    f8b_preparing_summarytables_probabilities_no_perc(name, final_df)  
                
           #     f8_8w_plotting_tables_probabilities_no_perc(name, df, 8, "8_weeks")
           #    f8b_8w_preparing_summarytables_probabilities_no_perc(name, final_df)  
                
           #     f8_12w_plotting_tables_probabilities_no_perc(name, df, 12, "12_weeks")
          #      f8b_12w_preparing_summarytables_probabilities_no_perc(name, final_df) 
                                
                #plot tables for price change in $/ton
            #    f9_plotting_tables_probabilities_no_perc_downs(name, df, 4, "4_weeks")
             #   f9b_preparing_summarytables_probabilities_no_perc_downs(name, final_df_downside)  
                
                #plot tables for price change in $/ton
           #     f9_8w_plotting_tables_probabilities_no_perc_downs(name, df, 8, "8_weeks")
             #   f9b_8w_preparing_summarytables_probabilities_no_perc_downs(name, final_df_downside)  
                
                #plot tables for price change in $/ton
           #     f9_12w_plotting_tables_probabilities_no_perc_downs(name, df, 12, "12_weeks")
             #   f9b_12w_preparing_summarytables_probabilities_no_perc_downs(name, final_df_downside)  
                         
            except Exception as e:
                print("An error occurred:")
                traceback.print_exc() 
         
        f3c_plotting_summarytables_probabilities(df_concat)
        f4c_plotting_summarytables_pricechange(df_concat_pxchange)
        f5c_plotting_summarytables_pricechange_usd(df_concat_pxchange_usd)
       # f8c_plotting_summarytables_probabilities_no_perc(df_concat_pxchange_noperc)
        #f8c_8w_plotting_summarytables_probabilities_no_perc(df_concat_pxchange_noperc_8w)
        #f8c_12w_plotting_summarytables_probabilities_no_perc(df_concat_pxchange_noperc_12w)
        #f9c_plotting_summarytables_probabilities_no_perc_downs(df_concat_pxchange_noperc_downside)
        #f9c_8w_plotting_summarytables_probabilities_no_perc_downs(df_concat_pxchange_noperc_downside_8w)
        #f9c_12w_plotting_summarytables_probabilities_no_perc_downs(df_concat_pxchange_noperc_downside_12w)
  
        f7_merging_summary_tables()
    except:
       pass

def f5_charts_spreads(country_from, country_to, name):
    df1['unique'] = df1['bate'] + "_" + df1['assessDate'].astype(str)
    df2['unique'] = df2['bate'] + "_" + df2['assessDate'].astype(str)
    right_join_df = pandas.merge(df1, df2, how='right', on='unique')
    
    right_join_df['spread_usd'] = right_join_df['value_x'] - right_join_df['value_y']
    right_join_df['spread_percent'] = (right_join_df['value_x'] / right_join_df['value_y'])-1
    right_join_df = right_join_df[['assessDate_x', 'bate_x', 'spread_usd','spread_percent' ]]
    right_join_df = right_join_df.dropna()
    
    db_pivot = pandas.pivot_table(right_join_df, 
                                values = 'spread_usd', 
                                index = ['assessDate_x'],
                                columns=['bate_x'], 
                                aggfunc = numpy.mean) 
    
    db_pivot.reset_index(inplace = True)
    db_pivot['year'] = db_pivot['assessDate_x'].dt.year
    db_pivot['weeknum'] = db_pivot['assessDate_x'].dt.isocalendar().week
    db_pivot['c'] = (db_pivot['h'] + db_pivot['l'])/2
    
    db_pivot2 = pandas.pivot_table(db_pivot, 
                                values = 'c', 
                                index = ['weeknum'],
                                columns = ['year'], 
                                aggfunc = numpy.mean)
    
    # Get the current week number (ISO week number)
    current_week = datetime.datetime.now().isocalendar().week  # e.g., 27 for current week in 2025
    
    # Apply forward fill only up to the current week number
    # Create a mask to identify rows up to the current week
    mask = db_pivot2.index <= current_week
    
    # Apply ffill only to rows up to the current week
    db_pivot2.loc[mask] = db_pivot2.loc[mask].fillna(method='ffill')
    
    db_pivot2.fillna('', inplace = True)
    db_pivot2.replace('', numpy.nan, inplace = True)
    db_pivot2 = db_pivot2.astype(float)
    
    try:
        db_pivot2.drop(columns = [2021, 2022], inplace = True)
    except:
        pass
    
    db_pivot2['Avg 10Y Ex 21 and 22'] = db_pivot2.mean(axis = 1)
    db_pivot2['Min'] = db_pivot2.min(axis = 1)
    db_pivot2['Max'] = db_pivot2.max(axis = 1)
    
    try: 
        db_pivot2 = db_pivot2[[2015, 2016, 2017, 2018, 2019, 2020, 2023, 2024, 2025, 'Avg 10Y Ex 21 and 22', 'Max', 'Min']]
    except:
        db_pivot2 = db_pivot2[[2020, 2023, 2024, 2025, 'Avg 10Y Ex 21 and 22', 'Max', 'Min']]
    
    db_pivot2.reset_index(inplace = True)
    db_pivot2 = db_pivot2.astype(float)
  
    start_date = pandas.Timestamp('2025-01-01')
    
    # Convert week numbers to dates by adding the appropriate number of days (weeks * 7)
    db_pivot2['Date'] = start_date + pandas.to_timedelta(db_pivot2['weeknum'] * 7 - 7, unit='D')
    db_pivot2['Formatted Date'] = db_pivot2['Date']
    
    try: 
        db_pivot2 = db_pivot2[['Formatted Date', 2015, 2016, 2017, 2018, 2019, 2020, 2023, 2024, 2025, 'Avg 10Y Ex 21 and 22', 'Max', 'Min']]
    except:
        db_pivot2 = db_pivot2[['Formatted Date', 2020, 2023, 2024, 2025, 'Avg 10Y Ex 21 and 22', 'Max', 'Min']]
    
    fig, ax = plt.subplots()
    
    db_pivot2.plot(x = 'Formatted Date',          
                     ylabel = "$/ton", 
                     xlabel = "",
                     fontsize = 10,
                     ax = ax,
                     linewidth = 0.3).legend(bbox_to_anchor = (1, 1), fontsize=7)
    
    plt.rcParams['font.family'] = 'calibri' 
    
    for line in ax.get_lines():
        if line.get_label() == '2025':
            line.set_linewidth(1.5)
            line.set_color('green')
            
    for line in ax.get_lines():
        if line.get_label() == '2024':
            line.set_linewidth(1.5)
            line.set_color('darkgrey')
            
    for line in ax.get_lines():
        if line.get_label() == 'Avg 10Y Ex 21 and 22':
            line.set_linewidth(1)
            line.set_linestyle('dashed')
            line.set_color('black')
            
    for line in ax.get_lines():
        if line.get_label() == 'Max' or line.get_label() == 'Min':
            line.set_linewidth(0.01)
            line.set_color('black')
            
    # Set axis tick colors to dark grey
    ax.tick_params(axis='x', colors = 'darkgrey', which = 'both', length = 0)
    ax.tick_params(axis='y', colors = 'darkgrey')
    
    # Set axis label colors to dark grey
    ax.xaxis.label.set_color('darkgrey')
    ax.yaxis.label.set_color('darkgrey')
            
    handles, labels = ax.get_legend_handles_labels()
    
    # Remove the last two rows (items) from the legend
    handles = handles[:-2]
    labels = labels[:-2]
    
    # Set global legend font color via rcParams
    plt.rcParams['legend.edgecolor'] = 'black'  # Optional: Add an edge color to the legend box
    plt.rcParams['legend.labelcolor'] = 'grey'  # Set font color for legend text
    
    # Create the legend with only the desired rows
    ax.legend(handles, labels, loc = 'upper right', fontsize = 'small', ncol = 3, bbox_to_anchor = (0.8, -0.08), frameon = False)
    
    # Keep only the left (y-axis) and bottom (x-axis) spines
    ax.spines['top'].set_visible(False)   # Remove top spine
    ax.spines['right'].set_visible(False) # Remove right spine
    
    # Make all the spines (borders) thinner
    for spine in ax.spines.values():
        spine.set_linewidth(0.3)  # Set the thickness (e.g., 0.5 for thinner)
    
    # Optionally, you can also remove ticks if needed
    ax.tick_params(left = False, bottom = False)
    
    #add a row in zero
    plt.axhline(y = 1, color = 'darkgrey', linestyle = 'dashed', linewidth = 0.5)
    
    plt.title(name + " Granular Urea Price Spread (Ex 21-22)", color='grey', fontsize=12, fontweight='bold')
    
    # Format x-axis to show only month names
    #ax.xaxis.set_major_formatter(mdates.DateFormatter('%x'))
    
    plt.savefig(working_dir + "//spreads//" + name + " Price Spreads", dpi = 200,bbox_inches = 'tight')
    
    # Get the last valid (non-NaN) index in the '2024' column
    last_valid_idx = db_pivot2[2025].last_valid_index()
    
    # Get the last valid value
    last_valid_value = db_pivot2.loc[last_valid_idx, 2025]
    
    # Get the last valid value
    last_valid_value_avg = db_pivot2.loc[last_valid_idx, 'Avg 10Y Ex 21 and 22']
    
    spreads_seasonal_list.update({name: last_valid_value})
    spreads_seasonal_normal.update({name: last_valid_value_avg})
    
    plt.show()

def f6_charts_spreads_seasonals(country_from, country_to, name):
    df1['unique'] = df1['bate'] + "_" + df1['assessDate'].astype(str)
    df2['unique'] = df2['bate'] + "_" + df2['assessDate'].astype(str)
    right_join_df = pandas.merge(df1, df2, how='right', on='unique')
    
    right_join_df['spread_usd'] = right_join_df['value_x'] - right_join_df['value_y']
    right_join_df['spread_percent'] = (right_join_df['value_x'] / right_join_df['value_y'])-1
    right_join_df = right_join_df[['assessDate_x', 'bate_x', 'spread_usd','spread_percent' ]]
    right_join_df = right_join_df.dropna()
    
    db_pivot = pandas.pivot_table(right_join_df, 
                                values = 'spread_usd', 
                                index = ['assessDate_x'],
                                columns=['bate_x'], 
                                aggfunc = numpy.mean) 
    
    db_pivot.reset_index(inplace = True)
    db_pivot['year'] = db_pivot['assessDate_x'].dt.year
    db_pivot['weeknum'] = db_pivot['assessDate_x'].dt.isocalendar().week
    db_pivot['c'] = (db_pivot['h'] + db_pivot['l'])/2
    
    db_pivot_b = pandas.pivot_table(db_pivot, 
                                values = 'c', 
                                index = ['weeknum'],
                                columns = ['year'], 
                                aggfunc = numpy.mean)
    
    
    db_pivot2 = db_pivot_b.div(db_pivot_b.iloc[0])
    
    #fill all empty values in columns excluding in column 2024    
    db_pivot2.loc[:, db_pivot2.columns != 2025] = db_pivot2.loc[:, db_pivot2.columns != '2025'].fillna(method='ffill')
    
    db_pivot2.fillna('', inplace = True)
    db_pivot2.replace('', numpy.nan, inplace = True)
    db_pivot2 = db_pivot2.astype(float)
    
    try:
        db_pivot2.drop(columns = [2021, 2022], inplace = True)
    except:
        pass
    
    db_pivot2['Avg 10Y Ex 21 and 22'] = db_pivot2.mean(axis = 1)

    
    db_pivot2 = db_pivot2[[2024, 2025, 'Avg 10Y Ex 21 and 22']]
    db_pivot2['Min'] = db_pivot2.min(axis = 1)
    db_pivot2['Max'] = db_pivot2.max(axis = 1)

    db_pivot2.reset_index(inplace = True)
    db_pivot2 = db_pivot2.astype(float)
  
    start_date = pandas.Timestamp('2025-01-01')
    
    # Convert week numbers to dates by adding the appropriate number of days (weeks * 7)
    db_pivot2['Formatted Date'] = start_date + pandas.to_timedelta(db_pivot2['weeknum'] * 7 - 7, unit = 'D')
    db_pivot2['Formatted Date'] = db_pivot2['Formatted Date'].dt.to_pydatetime()
    db_pivot2['Formatted Date'] = db_pivot2['Formatted Date'].dt.strftime('%Y-%m-%d')
    
    db_pivot2 = db_pivot2[['Formatted Date', 2024, 2025, 'Avg 10Y Ex 21 and 22', 'Max', 'Min']]

    fig, ax = plt.subplots()
    db_pivot2.plot(x = 'Formatted Date',          
                     ylabel = "indexed by jan 1st", 
                     xlabel = "",
                     fontsize = 10,
                     ax = ax,
                     linewidth = 0.3).legend(bbox_to_anchor = (1, 1), fontsize=7)
    
    plt.rcParams['font.family'] = 'calibri' 
     
    plt.fill_between(x = db_pivot2['Formatted Date'], y1 = db_pivot2['Min'], y2 = db_pivot2['Max'], color = 'whitesmoke')
    
    for line in ax.get_lines():
        if line.get_label() == '2025':
            line.set_linewidth(1.5)
            line.set_color('green')
            
    for line in ax.get_lines():
        if line.get_label() == '2024':
            line.set_linewidth(1.5)
            line.set_color('darkgrey')
            
    for line in ax.get_lines():
        if line.get_label() == 'Avg 10Y Ex 21 and 22':
            line.set_linewidth(1)
            line.set_linestyle('dashed')
            line.set_color('black')
            
    for line in ax.get_lines():
        if line.get_label() == 'Max' or line.get_label() == 'Min':
            line.set_linewidth(0.01)
            line.set_color('black')
            
    # Set axis tick colors to dark grey
    ax.tick_params(axis='x', colors = 'darkgrey')
    ax.tick_params(axis='y', colors = 'darkgrey')
    
    # Set axis label colors to dark grey
    ax.xaxis.label.set_color('darkgrey')
    ax.yaxis.label.set_color('darkgrey')
            
    handles, labels = ax.get_legend_handles_labels()
    
    # Remove the last two rows (items) from the legend
    handles = handles[:-2]
    labels = labels[:-2]
    
    # Format with 1 decimal place
    ax.yaxis.set_major_formatter(PercentFormatter(xmax = 1, decimals=0))
    
    # Set global legend font color via rcParams
    plt.rcParams['legend.edgecolor'] = 'black'  # Optional: Add an edge color to the legend box
    plt.rcParams['legend.labelcolor'] = 'grey'  # Set font color for legend text
    
    # Create the legend with only the desired rows
    ax.legend(handles, labels, loc = 'upper right', fontsize = 'small', ncol=3, bbox_to_anchor=(0.8, -0.08), frameon=False)
    
    # Keep only the left (y-axis) and bottom (x-axis) spines
    ax.spines['top'].set_visible(False)   # Remove top spine
    ax.spines['right'].set_visible(False) # Remove right spine
    
    # Make all the spines (borders) thinner
    for spine in ax.spines.values():
        spine.set_linewidth(0.3)  # Set the thickness (e.g., 0.5 for thinner)
   
    #add a row in zero
    plt.axhline(y = 1, color = 'darkgrey', linestyle = 'dashed', linewidth = 0.5)
    
    # Optionally, you can also remove ticks if needed
    ax.tick_params(left = False, bottom = False)
    plt.title(name + " Spread Seasonality (Ex 21-22)", color = 'grey', fontsize = 12, fontweight = 'bold')
    plt.savefig(working_dir + "//spread_seasonality//" + name + " Spread Seasonality Prices", dpi = 200,bbox_inches = 'tight')
    
    plt.show()

def f0_printing_spreads():
    global df1
    global df2
    global df_arbs
    global spreads_seasonal_list
    global spreads_seasonal_normal
    
    #list with all spreads to be calculated
    spreads_list = [
        ('FGUBC04', 'FGUND04', 'Brazil vs USA'),
        ('FGUBC04', 'FPUIA04', 'Brazil vs India'),
        ('FGUBC04', 'FGUFA04', 'Brazil vs France'),
        ('FGUBC04', 'FGUAB04', 'Brazil vs Algeria'),
        ('FGUBC04', 'FGUBA04', 'Brazil vs Baltics'),
        ('FGUBC04', 'FGUMA04', 'Brazil vs Middle East'),
        ('FGUBC04', 'FGUEA04', 'Brazil vs Egypt'),
        ('FGUBC04', 'FGUAA04', 'Brazil vs Indonesia'),
        ('FGUBC04', 'FGUCB04', 'Brazil vs China'),
        ('FGUBC04', 'FGUCA04', 'Brazil vs Caribbean'),
        
        ('FGUND04', 'FPUIA04', 'USA vs India'),
        ('FGUND04', 'FGUFA04', 'USA vs France'),
        ('FGUND04', 'FGUAB04', 'USA vs Algeria'),
        ('FGUND04', 'FGUBA04', 'USA vs Baltics'),
        ('FGUND04', 'FGUMA04', 'USA vs Middle East'),
        ('FGUND04', 'FGUEA04', 'USA vs Egypt'),
        ('FGUND04', 'FGUAA04', 'USA vs Indonesia'),
        ('FGUND04', 'FGUCB04', 'USA vs China'),
        ('FGUND04', 'FGUCA04', 'USA vs Caribbean'),
        
        ('FPUIA04', 'FGUFA04', 'India vs France'),
        ('FPUIA04', 'FGUAB04', 'India vs Algeria'),
        ('FPUIA04', 'FGUBA04', 'India vs Baltics'),
        ('FPUIA04', 'FGUMA04', 'India vs Middle East'),
        ('FPUIA04', 'FGUEA04', 'India vs Egypt'),
        ('FPUIA04', 'FGUAA04', 'India vs Indonesia'),
        ('FPUIA04', 'FGUCB04', 'India vs China'),
        ('FPUIA04', 'FGUCA04', 'India vs Caribbean'),
        
        ('FGUFA04', 'FGUAB04', 'France vs Algeria'),
        ('FGUFA04', 'FGUBA04', 'France vs Baltics'),
        ('FGUFA04', 'FGUMA04', 'France vs Middle East'),
        ('FGUFA04', 'FGUEA04', 'France vs Egypt'),
        ('FGUFA04', 'FGUAA04', 'France vs Indonesia'),
        ('FGUFA04', 'FGUCB04', 'France vs China'),
        ('FGUFA04', 'FGUCA04', 'France vs Caribbean'),
        
        ('FGUAB04', 'FGUBA04', 'Algeria vs Baltics'),
        ('FGUAB04', 'FGUMA04', 'Algeria vs Middle East'),
        ('FGUAB04', 'FGUEA04', 'Algeria vs Egypt'),
        ('FGUAB04', 'FGUAA04', 'Algeria vs Indonesia'),
        ('FGUAB04', 'FGUCB04', 'Algeria vs China'),
        ('FGUAB04', 'FGUCA04', 'Algeria vs Caribbean'),
        
        ('FGUEA04', 'FGUBA04', 'Egypt vs Baltics'),
        ('FGUEA04', 'FGUMA04', 'Egypt vs Middle East'),
        ('FGUEA04', 'FGUAA04', 'Egypt vs Indonesia'),
        ('FGUEA04', 'FGUCB04', 'Egypt vs China'),
        ('FGUEA04', 'FGUCA04', 'Egypt vs Caribbean'),
        
        ('FGUMD04', 'FGUMA04', 'Middle East vs Baltics'),
        ('FGUMD04', 'FGUMA04', 'Middle East vs Indonesia'),
        ('FGUMD04', 'FGUMA04', 'Middle East vs China'),
        ('FGUMD04', 'FGUMA04', 'Middle East vs Caribbean'),
        
        ('FGUBA04', 'FGUAA04', 'Baltics vs Indonesia'),
        ('FGUBA04', 'FGUCB04', 'Baltics vs China'),
        ('FGUBA04', 'FGUCA04', 'Baltics vs Caribbean'),
        
        ('FGUAA04', 'FGUCB04', 'Indonesia vs China'),
        ('FGUAA04', 'FGUCA04', 'Indonesia vs Caribbean'),
        
        ('FGUCB04', 'FGUCA04', 'China vs Caribbean')
   ]    

    #create blank list for spreads
    spreads_seasonal_list = {}
    spreads_seasonal_normal = {}
    
    for country_from, country_to, name in spreads_list:
        print(country_from, country_to, name)
    
        df1 = market_data_directories.get_assessments_by_symbol_historical(symbol = country_from, bate = ["h", "l"], assess_date_gte = date(2013, 1, 1))
        
        #converting USA Short ton to Metric tons
        if country_from == "FGUND04":
            df1['value'] = df1['value'] / 0.907185
            #save the latest available data in csv
            df1.to_csv(working_dir + "//latest_data//" + name + "_countryfrom.csv", index = True)
        try:
            df2 = market_data_directories.get_assessments_by_symbol_historical(symbol = country_to, bate = ["h", "l"], assess_date_gte = date(2013, 1, 1))
        except:
            pass
        if country_to == "FGUND04":
            df2['value'] = df2['value'] / 0.907185
            #save the latest available data in csv
            df2.to_csv(working_dir + "//latest_data//" + name + "_countryto.csv", index = True)
            
        f6_charts_spreads_seasonals(country_from, country_to, name)
        f5_charts_spreads(country_from, country_to, name)  
    
    df_arbs_current = pandas.DataFrame(spreads_seasonal_list,index = [0])   
    df_arbs_normal = pandas.DataFrame(spreads_seasonal_normal,index = [0])   
    df_arbs_current.to_csv(working_dir + "df_arbs_current.csv", index = True) 
    df_arbs_normal.to_csv(working_dir + "df_arbs_normal.csv", index = True) 
    
    # Concatenate the DataFrames vertically
    df_combined = pandas.concat([df_arbs_current, df_arbs_normal], ignore_index = True)
#    print(df_combined)
    
    # Divide the first row by the second row
    result = (df_combined.iloc[0] / df_combined.iloc[1]) -1
    
    # Create a new DataFrame with the result
    df_arbs = pandas.DataFrame([result])
    
    # Set the column names of the result DataFrame to match the original DataFrames
    df_arbs.columns = df_arbs_current.columns

    return df_arbs
   
def f8_arbitrage_matrix():    

    # Convert to long format
    long_df = pandas.DataFrame()
    
    for col in df_arbs.columns:
        country1, country2 = col.split(' vs ')
        temp_df = pandas.DataFrame({
            'Country1': [country1] * len(df_arbs),
            'Country2': [country2] * len(df_arbs),
            'Value': df_arbs[col]
        })
        long_df = pandas.concat([long_df, temp_df], ignore_index=True)
    
    # Reshape the DataFrame
    pivot_df = long_df.pivot(index='Country2', columns='Country1', values='Value')
    
    # Reset index to make Country2 a column
    pivot_df.reset_index(inplace = True)
    
    # Count non-null values in each column
    column_counts = pivot_df.count()
    
    # Sort columns by non-null count in descending order
    column_order = column_counts.sort_values(ascending=False).index
    
    # Reorder the DataFrame
    pivot_df = pivot_df[column_order]
    
    # Count non-null values in each row
    pivot_df['non_null_count'] = pivot_df.count(axis=1)
    
    # Sort by non-null count in descending order
    pivot_df = pivot_df.sort_values(by = 'non_null_count', ascending=False)   
    
    pivot_df.drop('non_null_count', axis = 1, inplace = True)
      
    pivot_df.to_csv(working_dir + "arbitrages_normal_melt.csv", index = True)   
    
f0_printing_charts_tables()
#f0_printing_spreads()
#f8_arbitrage_matrix()