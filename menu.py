from main_code import *


dataset_shapes,dataset_coloumns=about_the_data(datasets)



def main_menu():
    print("="*60)
    print("="*60)
    print()
    print("AIR POLLUTION AND AIR QUALITY ANALYZER")
    print()
    print("LOCATION: ",location)
    print("DATA AVAILABLE: ",first_date_text,"TO",last_date_text)
    print()
    print("="*60)
    print("="*60)
    print()
    print()
    print("MAIN MENU")
    print()
    print("1. Data Overview")
    print("2. Worst & Best Air")
    print("3. Health Limits(WHO)")
    print("4. What Causes Bad Air")
    print("5. Pollutant Profiles")
    print("6. Compare Years")
    print("0. Exit")
    print()
    mm_option=get_choice("Select an option(0-6): ",0,6)
    return mm_option



def about_data(datasets, dataset_names,dataset_shapes,dataset_coloumns):

    print_heading("HOME > DATA OVERVIEW > ABOUT THE DATA")
    print("LOCATION: ",location)
    print("NO OF DATASETS: ",len(datasets))
    print("CLEANED RECORDS: ",cleaning_report["final_rows"])
    print()

    for i in range(len(datasets)):
        print(dataset_names[i])
        print("SHAPE: ",dataset_shapes[i])
        print("COLUMNS: ",dataset_coloumns[i])
        print()

    print("NOTE: Both datasets are model based estimates (OpenWeather and Open-Meteo),")
    print("      not readings from ground sensors.")
    print()
    get_choice("Type 0 to go back: ",0,0)



def preview_records():

    print_heading("HOME > DATA OVERVIEW > PREVIEW RECORDS")
    print("Select the table")
    print("1. Pollution data (raw)")
    print("2. Weather data (raw)")
    print("3. Cleaned and merged data")
    table_option=get_choice("Select an option(1-3): ",1,3)
    print()
    print("Select the rows to show")
    print("1. First rows")
    print("2. Last rows")
    print("3. Both")
    rows_option=get_choice("Select an option(1-3): ",1,3)
    print()
    print("Select the number of rows")
    print("1. 5 rows")
    print("2. 10 rows")
    print("3. 20 rows")
    count_option=get_choice("Select an option(1-3): ",1,3)
    print()

    row_counts=[5,10,20]
    row_count=row_counts[count_option-1]

    if table_option==1:
        table=pollution_data
        table_name="POLLUTION DATA (RAW)"
    elif table_option==2:
        table=weather_data
        table_name="WEATHER DATA (RAW)"
    else:
        table=merged_data[preview_columns]
        table_name="CLEANED AND MERGED DATA (SELECTED COLUMNS)"

    print(table_name)
    print("TOTAL ROWS: ",table.shape[0])
    print()
    if rows_option==1 or rows_option==3:
        print("FIRST",row_count,"ROWS")
        print(table.head(row_count))
        print()
    if rows_option==2 or rows_option==3:
        print("LAST",row_count,"ROWS")
        print(table.tail(row_count))
        print()
    get_choice("Type 0 to go back: ",0,0)



def show_cleaning_report():

    print_heading("HOME > DATA OVERVIEW > MISSING DATA AND CLEANING REPORT")

    print("POLLUTION DATA")
    print("HOURS EXPECTED: ",cleaning_report["hours_expected"])
    print("HOURS PRESENT: ",cleaning_report["hours_present"])
    print("MISSING HOURS: ",cleaning_report["hours_expected"]-cleaning_report["hours_present"])
    print()
    print(pollution_missing_summary)
    print()
    print("WHAT WAS DONE")
    print("Duplicate timestamps removed: ",cleaning_report["duplicates_removed"])
    print("Invalid values set to missing: ",cleaning_report["invalid_values"])
    print("Rows marked as gaps by the source: ",cleaning_report["gap_rows"])
    print("Gaps up to",max_gap_hours,"hours filled by interpolation")
    print("Rows dropped (gap too long): ",cleaning_report["rows_dropped"])
    print("Values filled with median: ",cleaning_report["values_filled_median"])
    print("Values filled with mode (aqi): ",cleaning_report["values_filled_mode"])
    print("LONGEST GAP: ",cleaning_report["longest_gap_hours"],"hours")
    print()
    print()

    print("WEATHER DATA")
    print()
    print(weather_missing_summary)
    print()
    print("WHAT WAS DONE")
    print("Duplicate timestamps removed: ",cleaning_report["weather_duplicates_removed"])
    print("Invalid values set to missing: ",cleaning_report["weather_invalid_values"])
    print("Gaps up to",max_gap_hours,"hours filled by interpolation")
    print("Values filled with median: ",cleaning_report["weather_values_filled_median"])
    print("Columns removed: cloud")
    print()
    print()

    print("MERGING")
    print("Method: pollution (left) merged with weather on datetime_pkt")
    print("Rows without weather after merge: ",cleaning_report["rows_without_weather"])
    print("Merge and join give the same result: ",cleaning_report["merge_join_match"])
    print("FINAL TABLE: ",cleaning_report["final_rows"],"rows x",cleaning_report["final_columns"],"columns")
    print()
    get_choice("Type 0 to go back: ",0,0)



def data_overview(datasets, dataset_names,dataset_shapes,dataset_coloumns):

    while True:
        print_heading("HOME > DATA OVERVIEW")

        print("1. About the Data")
        print("2. Preview records")
        print("3. Missing data and Cleaning report")
        print()

        print("0. Back")
        print()
        do_option=get_choice("Select an option(0-3): ",0,3)
        print()

        if do_option==1:
            about_data(datasets, dataset_names,dataset_shapes,dataset_coloumns)
        elif do_option==2:
            preview_records()
        elif do_option==3:
            show_cleaning_report()
        else:
            break






#helper screens for the analysis options..
def choose_pollutant():
    print("Select the pollutant")
    for i in range(len(pollutant_names)):
        print(str(i+1)+". "+pollutant_names[i])
    pollutant_option=get_choice("Select an option(1-5): ",1,5)
    print()
    return pollutant_list[pollutant_option-1],pollutant_names[pollutant_option-1]


def choose_who_pollutant():
    print("Select the pollutant")
    print("1. PM2.5")
    print("2. PM10")
    who_option=get_choice("Select an option(1-2): ",1,2)
    print()
    who_columns=["pm2_5","pm10"]
    who_names=["PM2.5","PM10"]
    return who_columns[who_option-1],who_names[who_option-1]


def choose_year():
    years=sorted(daily_data["year"].unique())
    print("Select the period")
    print("1. All data")
    for i in range(len(years)):
        print(str(i+2)+". Only "+str(years[i]))
    period_option=get_choice("Select an option(1-"+str(len(years)+1)+"): ",1,len(years)+1)
    print()
    if period_option==1:
        return 0
    return int(years[period_option-2])





#worst and best air screens..
def worst_days_screen():

    print_heading("HOME > WORST & BEST AIR > WORST AND CLEANEST DAYS")
    column,name=choose_pollutant()
    print("Select the number of days")
    print("1. 5 days")
    print("2. 10 days")
    print("3. 20 days")
    count_option=get_choice("Select an option(1-3): ",1,3)
    print()

    day_counts=[5,10,20]
    day_count=day_counts[count_option-1]
    worst_days=get_day_ranking(column,day_count,False)
    cleanest_days=get_day_ranking(column,day_count,True)

    print(day_count,"WORST DAYS -",name,"daily average (ug/m3), sorted descending")
    print(worst_days)
    print()
    print(day_count,"CLEANEST DAYS -",name,"daily average (ug/m3), sorted ascending")
    print(cleanest_days)
    print()

    month_counts=worst_days.index.month.value_counts()
    common_month=month_names[month_counts.idxmax()-1]
    print("INSIGHT: The worst day was",worst_days.index[0].strftime("%d %b %Y"),"with",worst_days.iloc[0,0],"ug/m3.")
    print("         Most of these worst days fall in",common_month,"(",month_counts.max(),"of",day_count,").")
    print()
    get_choice("Type 0 to go back: ",0,0)



def best_hours_screen():

    print_heading("HOME > WORST & BEST AIR > BEST AND WORST HOURS")
    column,name=choose_pollutant()
    hour_profile=get_hour_profile(column)
    cleanest_hours=hour_profile.sort_values(ascending=True).head(5)
    worst_hours=hour_profile.sort_values(ascending=False).head(5)

    print(name,"average by hour of the day (ug/m3)")
    print()
    print("5 CLEANEST HOURS (ascending)")
    for hour in cleanest_hours.index:
        print(str(hour).zfill(2)+":00   ",cleanest_hours[hour])
    print()
    print("5 WORST HOURS (descending)")
    for hour in worst_hours.index:
        print(str(hour).zfill(2)+":00   ",worst_hours[hour])
    print()

    difference=round((hour_profile.max()-hour_profile.min())/hour_profile.min()*100,1)
    print("INSIGHT:",name,"is lowest around",str(hour_profile.idxmin()).zfill(2)+":00 (",hour_profile.min(),") and highest around",str(hour_profile.idxmax()).zfill(2)+":00 (",hour_profile.max(),").")
    print("         The worst hour is",difference,"% higher than the cleanest hour.")
    print()
    get_choice("Type 0 to go back: ",0,0)



def worst_months_screen():

    print_heading("HOME > WORST & BEST AIR > WORST MONTHS AND SEASONS")
    column,name=choose_pollutant()
    month_summary=get_month_summary(column)
    season_summary=get_season_summary(column)

    print(name,"BY MONTH (ug/m3), sorted from worst to best")
    print(month_summary)
    print()
    print(name,"BY SEASON (ug/m3), sorted from worst to best")
    print(season_summary)
    print()

    print("INSIGHT:",month_summary.index[0],"has the highest average",name,"(",month_summary["average"].iloc[0],") and",month_summary.index[-1],"the lowest (",month_summary["average"].iloc[-1],").")
    print("         The worst season is",season_summary.index[0],"and the best season is",season_summary.index[-1],".")
    print()
    get_choice("Type 0 to go back: ",0,0)



def weekday_screen():

    print_heading("HOME > WORST & BEST AIR > WEEKDAYS AND WEEKENDS")
    column,name=choose_pollutant()
    weekday_summary=get_weekday_summary(column)
    weekend_summary=get_weekend_summary(column)

    print(name,"BY DAY OF THE WEEK (ug/m3), sorted from worst to best")
    print(weekday_summary)
    print()
    print("WEEKDAYS: ",weekend_summary[False])
    print("WEEKENDS: ",weekend_summary[True])
    print()

    difference=round((weekend_summary[True]-weekend_summary[False])/weekend_summary[False]*100,1)
    print("INSIGHT:",weekday_summary.index[0],"is the most polluted day of the week for",name,".")
    print("         Weekends are",difference,"% different from weekdays (a negative value means cleaner).")
    print()
    get_choice("Type 0 to go back: ",0,0)



def worst_best_air():

    while True:
        print_heading("HOME > WORST & BEST AIR")

        print("1. Worst and cleanest days")
        print("2. Best and worst hours of the day")
        print("3. Worst months and seasons")
        print("4. Weekdays and weekends")
        print()

        print("0. Back")
        print()
        wb_option=get_choice("Select an option(0-4): ",0,4)
        print()

        if wb_option==1:
            worst_days_screen()
        elif wb_option==2:
            best_hours_screen()
        elif wb_option==3:
            worst_months_screen()
        elif wb_option==4:
            weekday_screen()
        else:
            break





#health limits screens..
def who_limit_screen():

    print_heading("HOME > HEALTH LIMITS (WHO) > DAYS ABOVE THE WHO LIMIT")
    column,name=choose_who_pollutant()
    year=choose_year()
    days,monthly=get_who_summary(column,year)

    if len(days)==0:
        print("No days available for this selection.")
        print()
        get_choice("Type 0 to go back: ",0,0)
        return

    days_over=int(days["over_limit"].sum())
    percent=round(days["over_limit"].mean()*100,1)
    average=round(days[column].mean(),1)
    times_limit=round(average/who_limits[column],1)

    print(name,"WHO 24-hour guideline: ",who_limits[column],"ug/m3 (WHO 2021 air quality guidelines)")
    print("DAYS ANALYSED: ",len(days))
    print("DAYS ABOVE THE LIMIT: ",days_over)
    print("PERCENT OF DAYS ABOVE THE LIMIT: ",percent,"%")
    print("AVERAGE DAY: ",average,"ug/m3 (",times_limit,"times the limit)")
    print()
    print("BY MONTH, sorted from worst to best")
    print(monthly)
    print()

    print("INSIGHT:",percent,"% of days were above the WHO limit, and the average day was",times_limit,"times the limit.")
    print("         The worst month is",monthly.index[0],"at",monthly["times_limit"].iloc[0],"times the limit.")
    print()
    get_choice("Type 0 to go back: ",0,0)



def aqi_screen():

    print_heading("HOME > HEALTH LIMITS (WHO) > AIR QUALITY CATEGORIES")
    aqi_summary=get_aqi_summary()

    print("HOURS IN EACH AIR QUALITY CATEGORY (aqi 1 to 5)")
    print(aqi_summary)
    print()

    common_label=aqi_summary["hours"].idxmax()
    poor_percent=round(aqi_summary.loc[["poor","very poor"],"percent"].sum(),1)
    print("INSIGHT: The most common category is",common_label,"(",aqi_summary["percent"].max(),"% of hours).")
    print("         Poor or very poor air was recorded in",poor_percent,"% of all hours.")
    print()
    get_choice("Type 0 to go back: ",0,0)



def health_limits():

    while True:
        print_heading("HOME > HEALTH LIMITS (WHO)")

        print("1. Days above the WHO limit")
        print("2. Air quality categories")
        print()

        print("0. Back")
        print()
        hl_option=get_choice("Select an option(0-2): ",0,2)
        print()

        if hl_option==1:
            who_limit_screen()
        elif hl_option==2:
            aqi_screen()
        else:
            break





#causes of bad air screens..
def wind_rain_screen():

    print_heading("HOME > WHAT CAUSES BAD AIR > WIND AND RAIN")
    column,name=choose_pollutant()
    wind_summary=get_wind_summary(column)
    rain_average,rain_hours,dry_average,dry_hours=get_rain_summary(column)

    print(name,"BY WIND BAND (ug/m3)")
    print("calm: below 1 m/s, light: 1 to 3, moderate: 3 to 5, strong: above 5")
    print(wind_summary)
    print()
    print("RAINY HOURS: ",rain_average,"(",rain_hours,"hours )")
    print("DRY HOURS: ",dry_average,"(",dry_hours,"hours )")
    print()

    if "calm" in wind_summary.index and "strong" in wind_summary.index:
        print("INSIGHT: Calm hours average",wind_summary.loc["calm","average"],"and strong wind hours",wind_summary.loc["strong","average"],"for",name,".")
    else:
        print("INSIGHT: Not every wind band has data, so calm and strong wind cannot be compared.")
    if rain_hours>0:
        rain_difference=round((rain_average-dry_average)/dry_average*100,1)
        print("         Rainy hours are",rain_difference,"% different from dry hours (a negative value means cleaner).")
    print()
    get_choice("Type 0 to go back: ",0,0)



def weather_factors_screen():

    print_heading("HOME > WHAT CAUSES BAD AIR > WEATHER FACTORS")
    column,name=choose_pollutant()
    relation=get_weather_relation(column)

    print("CORRELATION OF",name,"WITH EACH WEATHER FACTOR (strongest first)")
    print("(+1 moves together, -1 moves opposite, 0 no relation)")
    print(relation)
    print()

    strongest=relation.index[0]
    if relation.iloc[0]<0:
        direction="lower"
    else:
        direction="higher"
    print("INSIGHT: The strongest relation is with",strongest,"(",relation.iloc[0],"), higher",strongest,"goes with",direction,name,".")
    print("         This is an association, it does not prove a cause.")
    print()
    get_choice("Type 0 to go back: ",0,0)



def worst_hours_screen():

    print_heading("HOME > WHAT CAUSES BAD AIR > WORST HOURS COMPARED")
    column,name=choose_pollutant()
    limit,worst_count,table=get_worst_hours(column)

    print("WORST 5 PERCENT OF HOURS FOR",name,"(",worst_count,"hours at or above",limit,"ug/m3 )")
    print(table)
    print()

    print("INSIGHT: In the worst hours the average wind speed is",table.loc["wind_ms","worst_5_percent"],"m/s against",table.loc["wind_ms","the_rest"],"in other hours.")
    print("         Temperature is",table.loc["temp_c","worst_5_percent"],"C against",table.loc["temp_c","the_rest"],"C.")
    print()
    get_choice("Type 0 to go back: ",0,0)



def bad_air_causes():

    while True:
        print_heading("HOME > WHAT CAUSES BAD AIR")

        print("1. Wind and rain")
        print("2. Weather factors ranked")
        print("3. Worst hours compared with the rest")
        print()

        print("0. Back")
        print()
        bc_option=get_choice("Select an option(0-3): ",0,3)
        print()

        if bc_option==1:
            wind_rain_screen()
        elif bc_option==2:
            weather_factors_screen()
        elif bc_option==3:
            worst_hours_screen()
        else:
            break





#pollutant profile screens..
def statistics_screen():

    print_heading("HOME > POLLUTANT PROFILES > TYPICAL AND EXTREME LEVELS")
    statistics=get_statistics()

    print("STATISTICS OF EACH POLLUTANT (ug/m3)")
    print(statistics)
    print()

    print("AGGREGATION")
    print(merged_data[["pm2_5","pm10"]].agg(["count","mean","min","max"]).round(1))
    print()
    print("HOURS WITH AQI 4 OR HIGHER: ",int((merged_data["aqi"]>=4).sum()))
    print("HIGHEST PM2.5 HOUR: ",merged_data["pm2_5"].max(),"on",merged_data.loc[merged_data["pm2_5"].idxmax(),"datetime_pkt"])
    print()

    print("INSIGHT: PM2.5 has a mean of",statistics.loc["pm2_5","mean"],"and a median of",statistics.loc["pm2_5","50%"],".")
    if statistics.loc["pm2_5","mean"]>statistics.loc["pm2_5","50%"]:
        print("         The mean is above the median, so a few very polluted hours pull the average up.")
    else:
        print("         The mean is not above the median, so extreme spikes are not pulling the average up.")
    print()
    get_choice("Type 0 to go back: ",0,0)



def daily_pattern_screen():

    print_heading("HOME > POLLUTANT PROFILES > DAILY PATTERN")
    pattern=get_daily_pattern()

    print("PEAK AND LOWEST HOUR OF EACH POLLUTANT")
    print(pattern.to_string(index=False))
    print()

    print("INSIGHT: PM2.5 peaks at",pattern.loc[0,"peak_hour"],"while ozone (O3) peaks at",pattern.loc[2,"peak_hour"],".")
    print("         Traffic related NO2 peaks at",pattern.loc[1,"peak_hour"],"and CO at",pattern.loc[3,"peak_hour"],".")
    print()
    get_choice("Type 0 to go back: ",0,0)



def smoke_dust_screen():

    print_heading("HOME > POLLUTANT PROFILES > SMOKE OR DUST")
    smoke_table,relation=get_smoke_summary()

    print("PM2.5 / PM10 RATIO AND AMMONIA (NH3) BY MONTH")
    print("(a high ratio points to smoke and combustion, a low ratio to dust)")
    print(smoke_table)
    print()
    print("CORRELATION OF PM2.5 WITH NH3: ",relation)
    print()

    print("INSIGHT: The ratio is highest in",smoke_table["pm_ratio"].idxmax(),"(",smoke_table["pm_ratio"].max(),") and lowest in",smoke_table["pm_ratio"].idxmin(),"(",smoke_table["pm_ratio"].min(),").")
    print("         Ammonia is highest in",smoke_table["nh3"].idxmax(),".")
    print()
    get_choice("Type 0 to go back: ",0,0)



def structure_screen():

    print_heading("HOME > POLLUTANT PROFILES > CLEANED DATA STRUCTURE")
    print("INFO OF THE CLEANED AND MERGED DATA")
    print()
    merged_data.info()
    print()
    get_choice("Type 0 to go back: ",0,0)



def pollutant_profiles():

    while True:
        print_heading("HOME > POLLUTANT PROFILES")

        print("1. Typical and extreme levels")
        print("2. Daily pattern of pollutants")
        print("3. Smoke or dust")
        print("4. Cleaned data structure")
        print()

        print("0. Back")
        print()
        pp_option=get_choice("Select an option(0-4): ",0,4)
        print()

        if pp_option==1:
            statistics_screen()
        elif pp_option==2:
            daily_pattern_screen()
        elif pp_option==3:
            smoke_dust_screen()
        elif pp_option==4:
            structure_screen()
        else:
            break





#compare years screens..
def year_summary_screen():

    print_heading("HOME > COMPARE YEARS > YEAR BY YEAR SUMMARY")
    column,name=choose_who_pollutant()
    year_summary=get_year_summary(column)

    print(name,"SUMMARY OF EACH YEAR (ug/m3)")
    print(year_summary.to_string(index=False))
    print()
    print("NOTE: a year with less than 12 months_covered is a partial year, compare it carefully.")
    print()

    full_years=year_summary[year_summary["months_covered"]==12]
    if len(full_years)>=2:
        best_row=full_years.sort_values("average").iloc[0]
        worst_row=full_years.sort_values("average").iloc[-1]
        print("INSIGHT: Among full years,",int(best_row["year"]),"had the lowest average (",best_row["average"],") and",int(worst_row["year"]),"the highest (",worst_row["average"],").")
    else:
        print("INSIGHT: There are not enough full years for a fair comparison.")
    print()
    get_choice("Type 0 to go back: ",0,0)



def winter_screen():

    print_heading("HOME > COMPARE YEARS > WINTER AGAINST WINTER")
    column,name=choose_who_pollutant()
    winter_summary=get_winter_summary(column)

    print(name,"SUMMARY OF EACH WINTER, December to February (ug/m3)")
    print(winter_summary.to_string(index=False))
    print()
    print("NOTE: a winter with fewer than about 80 days is partial, compare it carefully.")
    print()

    full_winters=winter_summary[winter_summary["days"]>=80]
    if len(full_winters)>=2:
        best_row=full_winters.sort_values("average").iloc[0]
        worst_row=full_winters.sort_values("average").iloc[-1]
        print("INSIGHT: Among full winters, winter",best_row["winter"],"was the cleanest (",best_row["average"],") and",worst_row["winter"],"the most polluted (",worst_row["average"],").")
    else:
        print("INSIGHT: There are not enough full winters for a fair comparison.")
    print()
    get_choice("Type 0 to go back: ",0,0)



def compare_years():

    while True:
        print_heading("HOME > COMPARE YEARS")

        print("1. Year by year summary")
        print("2. Winter against winter")
        print()

        print("0. Back")
        print()
        cy_option=get_choice("Select an option(0-2): ",0,2)
        print()

        if cy_option==1:
            year_summary_screen()
        elif cy_option==2:
            winter_screen()
        else:
            break





#running the program..
while True:
    mm_option=main_menu()
    print()

    if mm_option==1:
        data_overview(datasets, dataset_names,dataset_shapes,dataset_coloumns)
    elif mm_option==2:
        worst_best_air()
    elif mm_option==3:
        health_limits()
    elif mm_option==4:
        bad_air_causes()
    elif mm_option==5:
        pollutant_profiles()
    elif mm_option==6:
        compare_years()
    elif mm_option==0:
        print("Thank you for using the analyzer.")
        break
