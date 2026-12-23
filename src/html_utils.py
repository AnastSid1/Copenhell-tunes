import re

import requests
from bs4 import BeautifulSoup
from wrapt_timeout_decorator import timeout

# urls
BASE_URL = "https://www.copenhell.dk"
COPENHELL_RATE_LIMIT = 20

# TimeOuts
MAX_ARTIST_TIME = 30
MAX_URI_TIME = 120


def unique(content):
    """Takes an iter and find the unique elements and return the simplified iter

    :param content: iter
                    Any iter that can be converted to a set
    :returns: iter
              an iter of same type but with only unique elements

    """

    the_type = type(content)
    return the_type(set(content))


def get_html_content():
    """Returns the HTML-code for the line-up of this year's Copenhell

    :returns: str
              html content

    """

    lineup_url = BASE_URL + "/program"
    response = requests.get(lineup_url, timeout=MAX_ARTIST_TIME)
    response.raise_for_status()
    return response.text


def sort_name(name):
    """Extracts the first word that is not "the"

    :param name: str
                 Artist name
    :returns: str
              Normalized name for sorting

    """
    regex = re.compile(r"^the\ ")

    return regex.sub("", name.lower()).strip()


def extract_artist_info(html):
    """Takes the line-up html and extracts the artist names

    :param html: str
                 line-up html
    :returns: List[str]
              A sorted list of unique artist names
    """

    soup = BeautifulSoup(html, features="html.parser")

    artist_names = []
    for link in soup.find_all("a", href=re.compile(r"/artist/")):
        heading = link.find(["h2", "h3", "h4"])
        name = (heading or link).get_text(" ", strip=True)
        if name:
            artist_names.append(name)

    artist_names = unique(artist_names)
    artist_names = [re.sub(r"\ \(.+\)", "", name).strip() for name in artist_names]

    return sorted(artist_names, key=sort_name)


@timeout(MAX_ARTIST_TIME)
def get_artist_names():
    """Return a list of artists sorted by name

    :returns: List[str]
              List of artists.

    """

    html = get_html_content()
    artist_names = extract_artist_info(html)
    return artist_names
