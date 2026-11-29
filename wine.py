import db_connection_handler

def create_wine(producer: str, appellation: str, country: str, main_region: str, subregions: list[str], name: str, varieties: list[str], tags: list[str]):
    print()