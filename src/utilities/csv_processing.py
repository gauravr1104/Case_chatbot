import os
from langchain_community.document_loaders import CSVLoader
import csv
import sys

class csvprocessor:
    def __init__(self, folder_path):
        self.folder_path = folder_path

    def load_csv_files(self):
        docs = []
        for file in os.listdir(self.folder_path):
            if file.endswith(".csv"):
                loader = CSVLoader(file_path=os.path.join(self.folder_path, file))
                docs.extend(loader.load())
        return docs 