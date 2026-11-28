from main_code import *


def main_menu():
    print("="*60)
    print("="*60)
    print()
    print("AIR POLLUTION AND AIR QUALITY ANALYZER")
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
    mm_option=int(input("Select an option(0-6): "))
    return mm_option

mm_option=main_menu()
dataset_shapes,dataset_coloumns=about_the_data(datasets)

def data_overview(datasets, dataset_names,dataset_shapes,dataset_coloumns):
    
    print("="*60)
    print("="*60)
    print()
    print("HOME > DATA OVERVIEW")
    print()
    print("="*60)
    print("="*60)
    print()
    print()

    print("1. About the Data")
    print("2. Preview records")
    print("3. Missing data and Cleaning report")
    print()

    print("0. Exit")
    do_option=int(input("Select an option(0-3): "))

    def about_data(datasets, dataset_names,dataset_shapes,dataset_coloumns):
    
        print("="*60)
        print("="*60)
        print()
        print("HOME > DATA OVERVIEW > About the Data")
        print()
        print("="*60)
        print("="*60)
        print()
        print()
        print("LOCATION: ",location)
        print("NO OF DATASETS: ",len(datasets))
        print()

        for i in range(len(datasets)):
            print(dataset_names[i])
            print("SHAPE: ",dataset_shapes[i])
            print("COLOUMNS: ",dataset_coloumns[i])                    
            print()
        i=int(input("Type 0 to exit. "))
        return i

    i=about_data(datasets, dataset_names,dataset_shapes,dataset_coloumns)
    if i==0:
        data_overview(datasets, dataset_names,dataset_shapes,dataset_coloumns)

    if do_option==1:
        about_data(datasets, dataset_names,dataset_shapes,dataset_coloumns)



if mm_option==1:
    data_overview(datasets, dataset_names,dataset_shapes,dataset_coloumns) 


    def preview_records():
        print("="*60)
        print("="*60)
        print()
        print("HOME > DATA OVERVIEW > Preview Records")
        print()
        print("="*60)
        print("="*60)
        print()
        print()
        
