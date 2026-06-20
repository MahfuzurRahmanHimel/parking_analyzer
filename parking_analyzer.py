import operator
import os

#column indices for the record tuples
LICENSE_PLATE = 0
DATE = 1
CHECK_IN = 2
CHECK_OUT = 3
SPOT_ID = 4
FEE = 5

# data validation 
def is_valid_record(parts):
    """
    Validates a split line record. 
    Prints the specific reason if invalid and returns False, otherwise returns True.
    """
    try:
        # 1. Check for exactly 6 columns
        if len(parts) != 6:
            raise ValueError(f"Incorrect number of fields (Expected 6, got {len(parts)})")
            
        plate, date, check_in, check_out, spot, fee = parts
        
        # 2. Licence Plate Validation: 2-6 chars, starts with Z, alphanumeric
        if not (2 <= len(plate) <= 6):
            raise ValueError(f"Invalid plate length '{plate}' (Must be between 2 and 6 characters)")
        if not plate.startswith('Z'):
            raise ValueError(f"Invalid plate '{plate}' (Must start with the letter 'Z')")
        if not plate.isalnum():
            raise ValueError(f"Invalid plate '{plate}' (Must contain only alphanumeric characters)")
            
        # 3. Date Validation: yyyy/mm/dd structure
        date_parts = date.split('/')
        if len(date_parts) != 3 or not all(p.isdigit() for p in date_parts):
            raise ValueError(f"Invalid date format '{date}' (Must be digits separated by '/')")
        if len(date_parts[0]) != 4 or len(date_parts[1]) != 2 or len(date_parts[2]) != 2:
            raise ValueError(f"Invalid date structure '{date}' (Must strictly follow yyyy/mm/dd)")

        # 4. Check-In & Check-Out Times Validation (HHMM strings)
        for time_str, label in [(check_in, "Check-In"), (check_out, "Check-Out")]:
            if len(time_str) != 4 or not time_str.isdigit():
                raise ValueError(f"Invalid {label} time '{time_str}' (Must be a 4-digit HHMM timestamp)")
            hh = int(time_str) // 100
            mm = int(time_str) % 100
            if not (0 <= hh <= 23 and 0 <= mm <= 59):
                raise ValueError(f"Invalid {label} time '{time_str}' (Hours must be 00-23, Minutes 00-59)")
                
        # Chronological Validation: Check-out must be >= Check-in
        if int(check_out) < int(check_in):
            raise ValueError(f"Chronological error (Check-Out '{check_out}' cannot be earlier than Check-In '{check_in}')")

        # 5. Parking Spot ID Validation: 1 letter followed by 1 or 2 digits
        if len(spot) < 2 or len(spot) > 3 or not spot[0].isalpha() or not spot[1:].isdigit():
            raise ValueError(f"Invalid Spot ID '{spot}' (Must be 1 letter followed by 1 or 2 digits)")

        # 6. Parking Fee Paid Validation: Whole number
        if not fee.isdigit():
            raise ValueError(f"Invalid Parking Fee '{fee}' (Must be a non-negative whole number)")

        # If no exceptions were raised, the record is completely valid
        return True

    except ValueError as error:
        # Catch the specific rule violation, print the custom message, and return False
        print(f"[Skipped Record] Detail: {error}")
        return False

# loading data set
def load_dataset():
    print('Loading dataset...')
    while True:
        filename = input('Enter dataset filename or (type "exit" to exit): ')
        if filename.lower() == 'exit':
            return None
        if not os.path.exists(filename):
            print(f'Error: file {filename} does not exist. please try again.\n')
            continue

        records = []
        skipped_count = 0

        try:
            with open(filename, 'r') as file:
                for line_num, line in enumerate(file, 1):
                    line = line.strip()
                    if not line:
                        continue #skip the empty line
                    line_array = line.split('|')
                    if is_valid_record(line_array):
                        #conver time and fees to integers for analysis
                        record_tuple = (
                            line_array[0],  #plates
                            line_array[1],  #date
                            int(line_array[2]), #checkin
                            int(line_array[3]), #checkout
                            line_array[4], #spot ID
                            int(line_array[5]), #fees
                        )
                        records.append(record_tuple)
                    else:
                        skipped_count += 1

                print(f"{'Licence Plate':<15}  {'Date':<12}   {'In':<5}   {'Out':<5}   {'Spot':<5}   {'Fee Paid':<8}")
                print("-" * 70)
                for r in records:
                    print(f"{r[LICENSE_PLATE]:<15}  {r[DATE]:<12}   {r[CHECK_IN]:04d}   {r[CHECK_OUT]:04d}    {r[SPOT_ID]:<5}    ${r[FEE]}")
                if skipped_count > 0:
                    print(f'Skipped {skipped_count} records due to invalid format.')
                print(f'\n successfully parsed {len(records)} records.\n')
                return records
        except Exception as e:
            print(f'An unexpected error occurred while reading the file: {e}\n')

# search licence history feature functions
def search_licence_history(records):
    print("\n--- Licence Plate History ---")
    # get unique licence plates using a set, then sort them alphabetically
    unique_plates = sorted(list(set(r[LICENSE_PLATE] for r in records)))

    plates_string = ", ".join(unique_plates)
    print(f"\nAvailable plates are: {plates_string}\n")

    l_plate = input('Enter licence plate number to view history (type "exit" to exit): ').strip().upper()

    found_records_plate = [
        r for r in records if r[LICENSE_PLATE] == l_plate
    ]
    if not found_records_plate:
        print(f'Error: licence plate number {l_plate} not found.\n')
        return

    # sort license plate by the date and check-in times
    found_records_plate.sort(key=operator.itemgetter(DATE, CHECK_IN))

    print(f"\nParking History for {l_plate}:")
    return parking_record_history(found_records_plate)

# get the asocieted parking records
def parking_record_history(l_plate_records):
    print(f"{'Licence Plate':<15}  {'Date':<12}   {'In':<5}   {'Out':<5}   {'Spot':<5}   {'Fee Paid':<8}")
    print("-" * 70)
    for r in l_plate_records:
        print(f"{r[LICENSE_PLATE]:<15}  {r[DATE]:<12}   {r[CHECK_IN]:04d}   {r[CHECK_OUT]:04d}    {r[SPOT_ID]:<5}    ${r[FEE]}")

# Peak hours analysis function
def peak_hours_analysis(records):
    print('--- peak hours Analysis---')

    hours_count = {hour:0 for hour in range(24)}
    for record in records:
        check_in_hour = record[CHECK_IN] // 100
        if 0 <= check_in_hour < 24:
            hours_count[check_in_hour] += 1

    # #sorting hours
    sorted_hours = sorted(hours_count.items(), key=operator.itemgetter(1), reverse=True)


    print(f"\n{'Check-In Hour':<15}  {'Total Vehicle Count':<15}")
    print("-" * 40)

    for hour, count in sorted_hours:
        if count > 0:
            print(f'{hour:02d}:00               {count:<15}')
    
    # # check if the dataset was entirely empty of active hours
    total_arrivals = sum(hours_count.values())
    if total_arrivals == 0:
        print("No vehicle check-ins recorded in the dataset.")

# daily revenue function
def daily_revenue(records):
    print("\n--- Daily Revenue Counter ---")
    
    total_revenue = 0
    unique_dates = sorted(list(set(r[DATE] for r in records)))

    print("\nAvailable Dates:")
    print(f"{'No.':<5}   {'Date':<12}")
    print("-" * 20)
    
    for index, date_val in enumerate(unique_dates, 1):
        print(f"{index}{'.':<5}   {date_val:<12}")
    print("-" * 20)


    while True:
        selection = input(f"Select a date by entering its number (1-{len(unique_dates)}): ").strip()
        if not selection.isdigit():
            print("[Invalid Input] Please enter a whole number.")
            continue
            
        selection_num = int(selection)
        if 1 <= selection_num <= len(unique_dates):
            # Target date found using the index map (adjusting for 0-based index)
            selected_date = unique_dates[selection_num - 1]
            break
        else:
            print(f"[Invalid Range] Please pick a number between 1 and {len(unique_dates)}.")

    # Calculate the revenue for the selected date
    total_revenue = 0
    for r in records:
        if r[DATE] == selected_date:
            total_revenue += r[FEE]
            
    # Output the final calculated revenue
    print(f"\n[Result] Total revenue generated on {selected_date}: ${total_revenue}")

# Average stay duration function
def avg_stay_time(records):
    print("\n--- Average Stay Duration per Date ---")
    
    if not records:
        print("No data available to calculate durations.")
        return

    # Use a dictionary to track accumulated minutes and vehicle counts per date
    # Structure: { 'yyyy/mm/dd': [total_minutes, vehicle_count] }
    date_stats = {}
    
    for r in records:
        date = r[DATE]
        
        # Calculate check-in total minutes from HHMM (Assignment Code Sample 4)
        from_mins = 60 * (r[CHECK_IN] // 100) + (r[CHECK_IN] % 100)
        
        # Calculate check-out total minutes from HHMM
        till_mins = 60 * (r[CHECK_OUT] // 100) + (r[CHECK_OUT] % 100)
        
        # Calculate the net duration for this specific vehicle stay
        duration = till_mins - from_mins
        
        # If the date is not in our tracker yet, initialize it
        if date not in date_stats:
            date_stats[date] = [0, 0]
        
        # Accumulate the stay minutes and increase the car count
        date_stats[date][0] += duration
        date_stats[date][1] += 1

    # Sort the dates chronologically using the operator module
    sorted_dates = sorted(date_stats.items(), key=operator.itemgetter(0))

    # Display the structured table of results
    print(f"\n{'Date':<12}  {'Average Stay Duration'}")
    print("-" * 40)
    
    for date, stats in sorted_dates:
        total_mins = stats[0]
        vehicle_count = stats[1]
        
        # Calculate the mathematical average and round it to the nearest whole minute
        avg_mins = round(total_mins / vehicle_count)
        
        # Convert the total average minutes back into Hours and Minutes (Assignment Code Sample 5)
        hours, minutes = divmod(avg_mins, 60)
        
        # Display the formatted output row
        print(f"{date }    {hours}h {minutes}m")

# main function
def main():
    print("=========================================")
    print("  Parking Site Exploratory Data Systems  ")
    print("=========================================\n")
    
    # load the data set
    records = load_dataset()
    if not records:
        print("Program closed. Goodbye!")
        return

    while True:
        #createing the menu for the programm 
        print("\n" + "=" * 30)
        print("            MAIN MENU            ")
        print("=" * 30)
        print("1. Licence Plate History")
        print("2. Peak Hours Analysis")
        print("3. Daily Revenue")
        print("4. Average Stay Duration")
        print("5. Exit the Program")
        print("=" * 30)

        # choosing an option by the number(1-5)
        choice = input("Select an option (1-5): ").strip()

        if choice == '1':
            search_licence_history(records)
        elif choice == '2':
            peak_hours_analysis(records)
        elif choice == '3':
            daily_revenue(records)
        elif choice == '4':
            avg_stay_time(records)
        elif choice == '5':
            print("\nExiting program. Thank you for using the application!")
            break
        else:
            print("\n[Invalid Option] Please enter a number between 1 and 5.")

# main function calling
if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt: 
        print("\n\nProgram forcibly closed by user. Goodbye!")

