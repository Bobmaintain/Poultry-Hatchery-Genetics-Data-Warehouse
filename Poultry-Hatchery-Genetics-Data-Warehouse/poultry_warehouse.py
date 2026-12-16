"""Command-line interface for the poultry warehouse."""
import argparse
from warehouse import initialize, load_data, validate, report, export_reports

def main():
    parser = argparse.ArgumentParser(description="Build and analyze the poultry hatchery/genetics warehouse")
    parser.add_argument("command", choices=["init", "load", "validate", "report", "export", "all"])
    parser.add_argument("--db", default="poultry_genetics_dw.db", help="SQLite database path")
    args = parser.parse_args() 
    db = args.db
    
    if args.command=="init": 
        initialize(db) 
        print(f"Initialized {db}")
        
    elif args.command=="load": 
        load_data(db) 
        print(f"Loaded sample data into {db}")
        
    elif args.command=="validate": 
        print(validate(db))
        
    elif args.command=="report":
        for name, rows in report(db).items():
            print(f"\n--- {name} ---")
            
            for row in rows: 
                print(row)
    
    elif args.command=="export": 
        export_reports(db) 
        print("CSV reports exported to output/")
    
    else:
        load_data(db) 
        print("Validation:", validate(db))
        
        for name, rows in report(db).items():
            print(f"\n--- {name} ---")
            
            for row in rows: 
                print(row)
                
        export_reports(db) 
        print("\nCSV reports exported to output/")
        
if __name__=="__main__": 
    main()
