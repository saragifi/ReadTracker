import requests
import json
from pathlib import Path
from datetime import date

BASE_DIR = Path(__file__).resolve().parent
LIBRARY_PATH = BASE_DIR / "data" / "library.json"


# book si aspetta un dizionario (chiave: valore) e restituisce un dizionario
def extract_book_info(book: dict) -> dict:
    key = book.get("key")
    cover_id = book.get("cover_i")
    isbns = book.get("isbn", [])
    subjects = book.get("subject", [])

    return {
        "title": book.get("title"),
        "subtitle": book.get("subtitle"),
        "authors": book.get("author_name", []),
        "first_publish_year": book.get("first_publish_year"),
        "pages_median": book.get("number_of_pages_median"),
        "languages": book.get("language", []),
        "isbn_sample": isbns[:2],
        "subjects_sample": subjects[:5],
        "openlibrary_url": f"https://openlibrary.org{key}" if key else None,
        "cover_url": (
            f"https://covers.openlibrary.org/b/id/{cover_id}-M.jpg"
            if cover_id
            else None
        ),
    }


def format_list(values: list, fallback: str = "N/A") -> str:
    return ", ".join(str(v) for v in values) if values else fallback


def print_book_summary(info: dict) -> None:
    print("\n=== Book Details ===")
    print(f"Title:      {info.get('title') or 'N/A'}")
    if info.get("subtitle"):
        print(f"Subtitle:   {info['subtitle']}")
    print(f"Authors:    {format_list(info.get('authors', []), 'Unknown')}")
    print(f"First Year: {info.get('first_publish_year') or 'N/A'}")
    if info.get("pages_median"):
        print(f"Pages (med):       {info['pages_median']}")
    print(f"Languages:  {format_list(info.get('languages', []))}")
    if info.get("subjects_sample"):
        print(f"Subjects:       {info['subjects_sample']}")
    if info.get("openlibrary_url"):
        print(f"Link:       {info['openlibrary_url']}")
    if info.get("cover_url"):
        print(f"Cover:      {info['cover_url']}")
    if info.get("status"):
        print(f"Status:     {info['status']}")
    if info.get("start_date"):
        print(f"Start date: {info['start_date']}")
    if info.get("end_date"):
        print(f"End date:   {info['end_date']}")


def load_library(path: Path = LIBRARY_PATH) -> list[dict]:
    if not path.exists():
        return []
    try:
        with path.open("r", encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, list) else []
    except json.JSONDecodeError:
        return []


def save_library(books: list[dict], path: Path = LIBRARY_PATH) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        json.dump(books, f, indent=2, ensure_ascii=False)


def find_existing_book(library: list[dict], book_info: dict) -> dict | None:
    url = book_info.get("openlibrary_url")
    if not url:
        return None
    for book in library:
        if book.get("openlibrary_url") == url:
            return book
    return None


def ask_status() -> str:
    print("In what library (1/2/3)")
    print("1) to_read\n2) reading\n3) finished")
    status_choice = input("Choose (1/2/3): ").strip()

    status_map = {"1": "to_read", "2": "reading", "3": "finished"}
    return status_map.get(status_choice, "to_read")


def ask_dates(status: str) -> tuple[str | None, str | None]:
    start_date = None
    end_date = None

    if status == "reading":
        start_input = input("Start date (YYYY-MM-DD): ").strip()
        if start_input:
            start_date = start_input

    elif status == "finished":
        start_input = input("Start date (YYYY-MM-DD): ").strip()
        if start_input:
            start_date = start_input

        end_input = input("Finish date (YYYY-MM-DD): ").strip()
        if end_input:
            end_date = end_input

    return start_date, end_date


def add_book_to_library(book_info: dict, library: list[dict]) -> None:
    add_book = input("Do you want to add this book to your libraries? (y/n)").strip().lower()
    if add_book in ["si", "sì", "yes", "y"]:
        status = ask_status()
        start_date, end_date = ask_dates(status)

        book_info["status"] = status
        book_info["start_date"] = start_date
        book_info["end_date"] = end_date

        library.append(book_info)
        save_library(library)
        print(f"Book added in '{status}'!")
    else:
        print("Book not added")


def main() -> None:
    search_title = input("Enter a book title to search: ").strip()
    if not search_title:
        print("Empty search query.")
        return

    try:
        response = requests.get(
            "https://openlibrary.org/search.json",
            params={"q": search_title, "limit": 1},
            timeout=10,
        )
        # solleva eccezione
        response.raise_for_status()
    except requests.RequestException as e:
        print(f"Network error: {e}")
        return

    docs = response.json().get("docs", [])
    if not docs:
        print("No book found.")
        return

    book_info = extract_book_info(docs[0])
    library = load_library()

    existing_book = find_existing_book(library, book_info)
    if existing_book:
        book_info["status"] = existing_book.get("status")
        book_info["start_date"] = existing_book.get("start_date")
        book_info["end_date"] = existing_book.get("end_date")

    print_book_summary(book_info)
    add_book_to_library(book_info, library)


if __name__ == "__main__":
    main()