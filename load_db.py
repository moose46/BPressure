# Press Shift+F10 to execute it or replace it with your code.
# Press Double Shift to search everywhere for classes, files, tool windows,
# actions, and settings.
# query_loader.py
import json
import os
from datetime import datetime

import psycopg2


def load_sql(filename):
    """Load SQL from a file."""
    with open(filename, 'r', encoding='utf-8') as file:
        return file.read()


def read_json_to_dict(file_path):
    """
    Reads a JSON file and returns its contents as a Python dictionary.

    :param file_path: Path to the JSON file
    :return: Dictionary containing JSON data, or None if an error occurs
    """
    # Check if file exists
    if not os.path.isfile(file_path):
        print(f"Error: File '{file_path}' does not exist.")
        return None

    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            data = json.load(file)  # Parse JSON into Python dict
            if not isinstance(data, dict):
                print("Error: JSON root element is not a dictionary.")
                return None
            return data
    except json.JSONDecodeError as e:
        print(f"Error: Invalid JSON format. {e}")
    except Exception as e:
        print(f"Error reading file: {e}")

    return None


class Readings:
    def __init__(self):
        try:
            self.conn = psycopg2.connect(host='red-barn', user='bob',
                                         password='admin',
                                         # database='postgres',
                                         dbname='health'
                                         )
        except Exception as e:
            print(e)
            exit()
        self.cur = self.conn.cursor()
        self.query = ''

    # def __del__(self):
    #     self.cur.close()
    #     self.conn.close()
    def record_count(self):
        try:
            self.query = load_sql(f".\\sql\\Scripts\\count_logs.sql")
            self.cur.execute(self.query)
            return self.cur.fetchone()[0]
        except Exception as e:
            print(e)

    def insert_reading(self, reading):
        try:
            # self.query = load_sql(f".\\sql\\Scripts\\insert_reading.sql")
            self.cur.execute(
                "insert into log (bpm,reading_date,dia,sys,reading_time) "
                "values ( %s,%s,%s,%s,%s)",
                (reading["bpm"], datetime.strptime(reading["date"], "%d.%m.%Y"),
                 reading["dia"],
                 reading["sys"], datetime.strptime(reading["time"], "%H:%M:%S")))
            # self.cur.execute(self.query)
            self.conn.commit()
        except Exception as e:
            print(f"{e}{self.query}")
            self.conn.rollback()


# Example usage
if __name__ == "__main__":
    file_name = "ubpm.json"  # Replace with your JSON file path
    json_dict = read_json_to_dict(file_name)

    r = Readings()
    if json_dict is not None:
        try:
            for log in json_dict['UBPM']['U2']:
                reading_date = datetime.strptime(log['date'], "%d.%m.%Y")
                todays_year_date = datetime.now().year
                if reading_date.year == todays_year_date:
                    print(log)
                    r.insert_reading(log)
        except Exception as e:
            print(e)

        print(r.record_count())
        print("JSON data loaded successfully:")
