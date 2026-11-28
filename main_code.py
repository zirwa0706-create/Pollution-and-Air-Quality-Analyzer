import pandas as pd




#loading datasets..

pollution_data=pd.read_csv("Data/pollution.csv",encoding="latin1",engine="python")
weather_data=pd.read_csv("Data/weather.csv", encoding="latin1",engine="python")




#configurations
location="sargodha"
dataset_names=["pollution.csv","weather.csv"]
datasets=[pollution_data,weather_data]





#exploring datasets..
def about_the_data(datasets):
    dataset_shapes=[]
    for i in range(len(datasets)):
        dataset_shapes.append((datasets[i]).shape)

    dataset_coloumns=[]
    for i in range(len(datasets)):
        dataset_coloumns.append((datasets[i]).columns.to_list())
    return dataset_shapes, dataset_coloumns





