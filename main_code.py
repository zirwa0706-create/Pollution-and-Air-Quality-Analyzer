import pandas as pd
import os




#configurations
location="sargodha"
dataset_names=["pollution.csv","weather.csv"]
max_gap_hours=3
pollutant_columns=["co","no","no2","o3","so2","pm2_5","pm10","nh3"]
weather_columns=["temp_c","humidity","rain_mm","pressure_hpa","wind_ms","wind_dir","radiation"]
preview_columns=["datetime_pkt","aqi","aqi_label","pm2_5","pm10","no2","o3","temp_c","humidity","wind_ms","season"]
aqi_labels={1:"good",2:"fair",3:"moderate",4:"poor",5:"very poor"}
season_map={12:"winter",1:"winter",2:"winter",3:"spring",4:"spring",5:"summer",6:"summer",7:"summer",8:"summer",9:"summer",10:"autumn",11:"autumn"}
weather_names={"temperature_2m":"temp_c","relative_humidity_2m":"humidity","precipitation":"rain_mm","surface_pressure":"pressure_hpa","cloud_cover":"cloud","wind_speed_10m":"wind_ms","wind_direction_10m":"wind_dir","shortwave_radiation":"radiation"}

#display settings..
pd.set_option("display.max_columns",None)
pd.set_option("display.width",200)




#loading datasets..

pollution_data=pd.read_csv("Data/pollution.csv",encoding="latin1",engine="python")

#finding the line where the weather table starts (the file can have location lines on top)
skip_lines=0
weather_file=open("Data/weather.csv",encoding="latin1")
for line in weather_file:
    if "temperature_2m" in line:
        break
    skip_lines=skip_lines+1
weather_file.close()

#the degree sign needs utf-8, if the file was saved by excel it needs latin1 instead
try:
    weather_data=pd.read_csv("Data/weather.csv",encoding="utf-8",engine="python",skiprows=skip_lines)
except UnicodeDecodeError:
    weather_data=pd.read_csv("Data/weather.csv",encoding="latin1",engine="python",skiprows=skip_lines)

datasets=[pollution_data,weather_data]





#helper functions..
def get_choice(message,lowest,highest):
    #keeps asking until the user types a valid number
    while True:
        try:
            choice=int(input(message))
            if choice>=lowest and choice<=highest:
                return choice
            print("Please enter a number between",lowest,"and",highest)
        except ValueError:
            print("Please enter a number only")


def print_heading(path):
    print("="*60)
    print("="*60)
    print()
    print(path)
    print("DATA AVAILABLE: ",first_date_text,"TO",last_date_text)
    print()
    print("="*60)
    print("="*60)
    print()
    print()


def fill_short_gaps(table,columns,max_gap):
    #fills missing values by interpolation but only if the gap is short
    for column in columns:
        is_missing=table[column].isna()
        gap_number=(is_missing!=is_missing.shift()).cumsum()
        gap_length=is_missing.groupby(gap_number).transform("sum")
        filled=table[column].interpolate(method="time",limit_area="inside")
        too_long=is_missing & (gap_length>max_gap)
        table[column]=filled.mask(too_long)
    return table


def longest_gap(column):
    #returns the length of the longest run of missing hours
    is_missing=column.isna()
    gap_number=(is_missing!=is_missing.shift()).cumsum()
    gap_length=is_missing.groupby(gap_number).transform("sum")
    return int(gap_length.max())





#exploring datasets..
def about_the_data(datasets):
    dataset_shapes=[]
    for i in range(len(datasets)):
        dataset_shapes.append((datasets[i]).shape)

    dataset_coloumns=[]
    for i in range(len(datasets)):
        dataset_coloumns.append((datasets[i]).columns.to_list())
    return dataset_shapes, dataset_coloumns





#cleaning pollution data..
pollution_clean=pollution_data.copy()

#removing hidden characters and spaces from column names
pollution_clean.columns=[name.replace("\xef\xbb\xbf","").replace("\ufeff","").strip() for name in pollution_clean.columns]

#fixing data types
pollution_clean["datetime_pkt"]=pd.to_datetime(pollution_clean["datetime_pkt"])
pollution_clean["is_gap"]=pollution_clean["is_gap"].astype(str).str.upper()=="TRUE"
number_columns=pollutant_columns+["aqi"]
pollution_clean[number_columns]=pollution_clean[number_columns].astype(float)

#removing duplicate timestamps
rows_loaded=len(pollution_clean)
pollution_clean=pollution_clean.drop_duplicates(subset="datetime_pkt",keep="first")
duplicates_removed=rows_loaded-len(pollution_clean)

#updating invalid values to missing (negative readings and aqi outside 1 to 5)
invalid_values=0
for column in pollutant_columns:
    invalid_rows=pollution_clean[column]<0
    invalid_values=invalid_values+int(invalid_rows.sum())
    pollution_clean.loc[invalid_rows,column]=float("nan")
invalid_aqi=(pollution_clean["aqi"]<1) | (pollution_clean["aqi"]>5)
invalid_values=invalid_values+int(invalid_aqi.sum())
pollution_clean.loc[invalid_aqi,"aqi"]=float("nan")

#rows marked as gaps by the source are treated as missing data
#(if your gap rows contain real looking values and you want to keep them, delete the next 3 lines)
gap_rows=int(pollution_clean["is_gap"].sum())
pollution_clean.loc[pollution_clean["is_gap"],number_columns]=float("nan")

#removing columns that are not needed
pollution_clean=pollution_clean.drop(columns=["datetime_utc","timestamp","is_gap"])

#making every missing hour visible by building a complete hourly time range
pollution_clean=pollution_clean.set_index("datetime_pkt")
full_range=pd.date_range(pollution_clean.index.min(),pollution_clean.index.max(),freq="h")
hours_expected=len(full_range)
hours_present=len(pollution_clean)
pollution_clean=pollution_clean.reindex(full_range)
pollution_clean.index.name="datetime_pkt"

#counting missing values before filling
pollution_missing_before=pollution_clean[number_columns].isna().sum()
longest_gap_hours=longest_gap(pollution_clean["pm2_5"])

#filling short gaps by interpolation
pollution_clean=fill_short_gaps(pollution_clean,pollutant_columns,max_gap_hours)
pollution_missing_after=pollution_clean[number_columns].isna().sum()

#dropping rows where pm2_5 or pm10 is still missing (gap was too long)
rows_before_drop=len(pollution_clean)
pollution_clean=pollution_clean.dropna(subset=["pm2_5","pm10"])
rows_dropped=rows_before_drop-len(pollution_clean)

#filling whatever is left (median for pollutants, mode for aqi)
values_filled_median=0
for column in pollutant_columns:
    values_filled_median=values_filled_median+int(pollution_clean[column].isna().sum())
    pollution_clean[column]=pollution_clean[column].fillna(pollution_clean[column].median())
aqi_mode=pollution_clean["aqi"].mode()[0]
values_filled_mode=int(pollution_clean["aqi"].isna().sum())
pollution_clean["aqi"]=pollution_clean["aqi"].fillna(aqi_mode).astype(int)

pollution_clean=pollution_clean.reset_index()

#summary table for the report screen
pollution_missing_summary=pd.DataFrame({"missing_before":pollution_missing_before,"missing_after":pollution_missing_after})
pollution_missing_summary["filled"]=pollution_missing_summary["missing_before"]-pollution_missing_summary["missing_after"]





#cleaning weather data..
weather_clean=weather_data.copy()

#removing hidden characters and spaces from column names
weather_clean.columns=[name.replace("\xef\xbb\xbf","").replace("\ufeff","").strip() for name in weather_clean.columns]

#renaming columns (matching the start of the name because the units are inside brackets)
for column in weather_clean.columns:
    if column.endswith("time"):
        weather_clean=weather_clean.rename(columns={column:"datetime_pkt"})
    for old_name in weather_names:
        if column.startswith(old_name):
            weather_clean=weather_clean.rename(columns={column:weather_names[old_name]})

#fixing data types
weather_clean["datetime_pkt"]=pd.to_datetime(weather_clean["datetime_pkt"])
weather_clean[weather_columns]=weather_clean[weather_columns].astype(float)

#removing cloud column (no analysis uses it) and duplicate timestamps
weather_clean=weather_clean.drop(columns=["cloud"])
weather_rows_loaded=len(weather_clean)
weather_clean=weather_clean.drop_duplicates(subset="datetime_pkt",keep="first")
weather_duplicates_removed=weather_rows_loaded-len(weather_clean)

#updating invalid values to missing
weather_invalid_values=0
invalid_rows=(weather_clean["humidity"]<0) | (weather_clean["humidity"]>100)
weather_invalid_values=weather_invalid_values+int(invalid_rows.sum())
weather_clean.loc[invalid_rows,"humidity"]=float("nan")
invalid_rows=(weather_clean["wind_dir"]<0) | (weather_clean["wind_dir"]>360)
weather_invalid_values=weather_invalid_values+int(invalid_rows.sum())
weather_clean.loc[invalid_rows,"wind_dir"]=float("nan")
for column in ["wind_ms","rain_mm","radiation"]:
    invalid_rows=weather_clean[column]<0
    weather_invalid_values=weather_invalid_values+int(invalid_rows.sum())
    weather_clean.loc[invalid_rows,column]=float("nan")

#counting missing values, then filling short gaps and leftovers
weather_clean=weather_clean.set_index("datetime_pkt")
weather_missing_before=weather_clean[weather_columns].isna().sum()
weather_clean=fill_short_gaps(weather_clean,weather_columns,max_gap_hours)
weather_missing_after=weather_clean[weather_columns].isna().sum()
weather_values_filled_median=int(weather_missing_after.sum())
for column in weather_columns:
    weather_clean[column]=weather_clean[column].fillna(weather_clean[column].median())
weather_clean=weather_clean.reset_index()

weather_missing_summary=pd.DataFrame({"missing_before":weather_missing_before,"missing_after":weather_missing_after})
weather_missing_summary["filled"]=weather_missing_summary["missing_before"]-weather_missing_summary["missing_after"]





#merging pollution and weather..
merged_data=pollution_clean.merge(weather_clean,on="datetime_pkt",how="left")
rows_without_weather=int(merged_data[weather_columns].isna().any(axis=1).sum())

#doing the same combination using join (index based) to compare with merge
pollution_indexed=pollution_clean.set_index("datetime_pkt")
weather_indexed=weather_clean.set_index("datetime_pkt")
joined_data=pollution_indexed.join(weather_indexed,how="left").reset_index()
merge_join_match=merged_data.equals(joined_data)

#merging the aqi lookup table (number to label)
aqi_table=pd.DataFrame({"aqi":list(aqi_labels.keys()),"aqi_label":list(aqi_labels.values())})
merged_data=merged_data.merge(aqi_table,on="aqi",how="left")





#adding new columns..
merged_data["hour"]=merged_data["datetime_pkt"].dt.hour
merged_data["month"]=merged_data["datetime_pkt"].dt.month
merged_data["year"]=merged_data["datetime_pkt"].dt.year
merged_data["weekday_name"]=merged_data["datetime_pkt"].dt.day_name()
merged_data["is_weekend"]=merged_data["datetime_pkt"].dt.weekday>=5
merged_data["season"]=merged_data["month"].map(season_map)
merged_data["is_daytime"]=merged_data["radiation"]>0
merged_data["wind_kmh"]=(merged_data["wind_ms"]*3.6).round(1)
merged_data["wind_band"]=pd.cut(merged_data["wind_ms"],bins=[-0.01,1,3,5,100],labels=["calm","light","moderate","strong"])
merged_data["pm_ratio"]=(merged_data["pm2_5"]/merged_data["pm10"].where(merged_data["pm10"]>0)).round(2)

merged_data=merged_data.sort_values("datetime_pkt").reset_index(drop=True)





#exporting the final cleaned dataset..
os.makedirs("Output",exist_ok=True)
merged_data.to_csv("Output/cleaned_hourly_data.csv",index=False)





#data availability (used in every screen heading)
first_date_text=merged_data["datetime_pkt"].min().strftime("%d %b %Y").upper()
last_date_text=merged_data["datetime_pkt"].max().strftime("%d %b %Y").upper()

#storing the cleaning numbers for the report screen
cleaning_report={
    "rows_loaded":rows_loaded,
    "duplicates_removed":duplicates_removed,
    "invalid_values":invalid_values,
    "gap_rows":gap_rows,
    "hours_expected":hours_expected,
    "hours_present":hours_present,
    "longest_gap_hours":longest_gap_hours,
    "rows_dropped":rows_dropped,
    "values_filled_median":values_filled_median,
    "values_filled_mode":values_filled_mode,
    "weather_rows_loaded":weather_rows_loaded,
    "weather_duplicates_removed":weather_duplicates_removed,
    "weather_invalid_values":weather_invalid_values,
    "weather_values_filled_median":weather_values_filled_median,
    "rows_without_weather":rows_without_weather,
    "merge_join_match":merge_join_match,
    "final_rows":len(merged_data),
    "final_columns":merged_data.shape[1]
}





#pipeline report (printed once when the program starts)
print("="*60)
print("PIPELINE REPORT")
print("="*60)
print("POLLUTION ROWS LOADED: ",rows_loaded)
print("WEATHER ROWS LOADED: ",weather_rows_loaded)
print("HOURS EXPECTED / PRESENT: ",hours_expected,"/",hours_present)
print("ROWS DROPPED (GAP TOO LONG): ",rows_dropped)
print("ROWS WITHOUT WEATHER AFTER MERGE: ",rows_without_weather)
print("MERGE AND JOIN GIVE SAME RESULT: ",merge_join_match)
print("FINAL TABLE: ",merged_data.shape[0],"ROWS x",merged_data.shape[1],"COLUMNS")
print("SAVED: Output/cleaned_hourly_data.csv")
print("="*60)
print()







#analysis configurations..
who_limits={"pm2_5":15,"pm10":45}
pollutant_list=["pm2_5","pm10","no2","o3","co"]
pollutant_names=["PM2.5","PM10","NO2","O3","CO"]
profile_list=["pm2_5","no2","o3","co"]
profile_names=["PM2.5","NO2","O3","CO"]
weather_list=["temp_c","humidity","rain_mm","pressure_hpa","wind_ms","radiation"]
month_names=["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]
min_valid_hours=18




#building the daily table..
hourly_data=merged_data.set_index("datetime_pkt")
daily_data=hourly_data[["aqi","pm2_5","pm10","no2","o3","co","temp_c","humidity","wind_ms"]].resample("D").mean()
daily_data["valid_hours"]=hourly_data["pm2_5"].resample("D").count()

#keeping only the days that have enough hourly readings
daily_data=daily_data[daily_data["valid_hours"]>=min_valid_hours]

daily_data["month"]=daily_data.index.month
daily_data["year"]=daily_data.index.year
daily_data["season"]=daily_data["month"].map(season_map)





#analysis functions (worst and best air)..
def get_day_ranking(column,count,ascending):
    #sorts the daily averages (descending for worst days, ascending for cleanest days)
    ranking=daily_data[[column]].sort_values(column,ascending=ascending).head(count)
    ranking.index.name="date"
    return ranking.round(1)


def get_hour_profile(column):
    #average of the pollutant for every hour of the day
    return merged_data.groupby("hour")[column].mean().round(1)


def get_month_summary(column):
    table=merged_data.groupby("month")[column].agg(["mean","max","count"]).round(1)
    table.columns=["average","highest","hours"]
    table=table.sort_values("average",ascending=False)
    table.index=[month_names[month-1] for month in table.index]
    return table


def get_season_summary(column):
    table=merged_data.groupby("season")[column].agg(["mean","max","count"]).round(1)
    table.columns=["average","highest","hours"]
    return table.sort_values("average",ascending=False)


def get_weekday_summary(column):
    table=merged_data.groupby("weekday_name")[column].mean().round(1)
    return table.sort_values(ascending=False)


def get_weekend_summary(column):
    return merged_data.groupby("is_weekend")[column].mean().round(1)





#analysis functions (health limits)..
def get_who_summary(column,year):
    #counts the days above the WHO limit (year 0 means all years)
    days=daily_data.copy()
    if year!=0:
        days=days[days["year"]==year].copy()
    days["over_limit"]=days[column]>who_limits[column]
    monthly=days.groupby("month").agg(average=(column,"mean"),days=(column,"count"),days_over=("over_limit","sum"))
    monthly["times_limit"]=monthly["average"]/who_limits[column]
    monthly=monthly.round(1).sort_values("times_limit",ascending=False)
    monthly.index=[month_names[month-1] for month in monthly.index]
    return days,monthly


def get_aqi_summary():
    #number of hours in each air quality category
    counts=merged_data["aqi_label"].value_counts()
    counts=counts.reindex(list(aqi_labels.values())).fillna(0).astype(int)
    table=pd.DataFrame({"hours":counts})
    table["percent"]=(table["hours"]/table["hours"].sum()*100).round(1)
    return table





#analysis functions (causes of bad air)..
def get_wind_summary(column):
    table=merged_data.groupby("wind_band",observed=True)[column].agg(["mean","count"]).round(1)
    table.columns=["average","hours"]
    return table


def get_rain_summary(column):
    #rainy hours against dry hours
    rain_hours=merged_data[merged_data["rain_mm"]>0][column]
    dry_hours=merged_data[merged_data["rain_mm"]==0][column]
    return round(rain_hours.mean(),1),len(rain_hours),round(dry_hours.mean(),1),len(dry_hours)


def get_weather_relation(column):
    #correlation of the pollutant with each weather factor, strongest first
    relation=merged_data[[column]+weather_list].corr()[column].drop(column)
    relation=relation.reindex(relation.abs().sort_values(ascending=False).index)
    return relation.round(2)


def get_worst_hours(column):
    #weather of the worst 5 percent hours compared with all other hours
    limit=merged_data[column].quantile(0.95)
    worst=merged_data[merged_data[column]>=limit]
    rest=merged_data[merged_data[column]<limit]
    table=pd.DataFrame({"worst_5_percent":worst[weather_list].mean(),"the_rest":rest[weather_list].mean()})
    table["difference"]=table["worst_5_percent"]-table["the_rest"]
    return round(limit,1),len(worst),table.round(2)





#analysis functions (pollutant profiles)..
def get_statistics():
    return merged_data[["pm2_5","pm10","no2","o3","so2","co","nh3"]].describe().T.round(1)


def get_daily_pattern():
    #peak hour and lowest hour of each pollutant
    rows=[]
    for i in range(len(profile_list)):
        profile=merged_data.groupby("hour")[profile_list[i]].mean()
        peak_hour=str(profile.idxmax()).zfill(2)+":00"
        low_hour=str(profile.idxmin()).zfill(2)+":00"
        rows.append([profile_names[i],peak_hour,low_hour,round(profile.max()/profile.min(),1)])
    return pd.DataFrame(rows,columns=["pollutant","peak_hour","lowest_hour","peak_vs_low"])


def get_smoke_summary():
    #pm2_5/pm10 ratio and ammonia by month
    table=merged_data.groupby("month").agg(pm_ratio=("pm_ratio","mean"),nh3=("nh3","mean")).round(2)
    table.index=[month_names[month-1] for month in table.index]
    relation=round(merged_data["pm2_5"].corr(merged_data["nh3"]),2)
    return table,relation





#analysis functions (compare years)..
def get_year_summary(column):
    #one small table per year, combined into one table with concat
    yearly_tables=[]
    for year in sorted(daily_data["year"].unique()):
        year_days=daily_data[daily_data["year"]==year]
        over_limit=year_days[column]>who_limits[column]
        year_summary=pd.DataFrame({
            "year":[year],
            "months_covered":[year_days["month"].nunique()],
            "days":[len(year_days)],
            "average":[round(year_days[column].mean(),1)],
            "highest":[round(year_days[column].max(),1)],
            "days_over_who":[int(over_limit.sum())],
            "percent_over_who":[round(over_limit.mean()*100,1)]
        })
        yearly_tables.append(year_summary)
    return pd.concat(yearly_tables,ignore_index=True)


def get_winter_summary(column):
    #one small table per winter (december to february), combined with concat
    winter_days=daily_data[daily_data["season"]=="winter"].copy()
    winter_days["winter_start"]=winter_days["year"].where(winter_days["month"]==12,winter_days["year"]-1)
    winter_tables=[]
    for start in sorted(winter_days["winter_start"].unique()):
        winter_part=winter_days[winter_days["winter_start"]==start]
        over_limit=winter_part[column]>who_limits[column]
        winter_summary=pd.DataFrame({
            "winter":[str(start)+"-"+str(start+1)],
            "days":[len(winter_part)],
            "average":[round(winter_part[column].mean(),1)],
            "highest":[round(winter_part[column].max(),1)],
            "days_over_who":[int(over_limit.sum())],
            "percent_over_who":[round(over_limit.mean()*100,1)]
        })
        winter_tables.append(winter_summary)
    return pd.concat(winter_tables,ignore_index=True)
