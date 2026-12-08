import requests


#book si aspetta un dizionario (chiave: valore) e restituisce un dizionario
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
    if info.get('pages_median'):
        print(f"Pages (med):       {info['pages_med']}")
    print(f"Languages:  {format_list(info.get('languages', []))}")
    if info.get("subjects_sample"):
        print(f"Subjects:       {info['subjects_sample']}")
    if info.get("openlibrary_url"):
        print(f"Link:       {info['openlibrary_url']}")
    if info.get("cover_url"):
        print(f"Cover:      {info['cover_url']}")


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
        response.raise_for_status()
    except requests.RequestException as e:
        print(f"Network error: {e}")
        return

    docs = response.json().get("docs", [])
    if not docs:
        print("No book found.")
        return

    book_info = extract_book_info(docs[0])
    print_book_summary(book_info)


if __name__ == "__main__":
    main()