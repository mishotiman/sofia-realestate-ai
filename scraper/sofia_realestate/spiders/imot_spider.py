import scrapy

class ImotSpider(scrapy.Spider):
    name = "imot_spider"
    allowed_domains = ["imot.bg"]
    start_urls = [
        # TODO: paste a search results URL from imot.bg here
        "https://www.imot.bg/obiavi/naemi/grad-sofiya/staya?type_home=2~3~4~5~6~7~9~"
    ]

    def parse(self, response):
        """Handle search results page - find listing links and next page link."""          # docstring, stores information about the function

        urls = response.css("a.title.saveSlink::attr(href)").getall()       # gets all listing URLs
        for url in urls:
            yield response.follow(url, callback=self.parse_listing)         # iterates and visits each listing's URL and handles it with the 'parse_listing' method

        url_next_page = response.css("a.next::attr(href)").get()            # gets the next page URL

        if url_next_page:
            yield response.follow(url_next_page, callback=self.parse)       # follows the next page URL, handles it with the 'parse' method

    def parse_listing(self, response):
        """Extract data from a single listing page."""

        parts = response.url.split("-") # response.url returns the page's url, split() splits the string into a list

        # external_id
        external_id = parts[1] # second element of the list is our ID of the sale/obiava
        
        # price
        price_string = response.css("div.cena::text").get() # returns something like "\n  890 €", needs strip, replace, strip again
        price = float(price_string.strip().replace("€", "").strip()) # cleans the price string, converts it into float

        # area
        area_string = response.xpath("//div[contains(text(), 'Площ:')]/strong/text()").get() # returns something like " 50 m", needs strip, replace, strip again
        area = float(area_string.strip().replace("m", "").strip()) # cleans the area string, converts it into float

        # description
        description_list = response.css("div.text ::text").getall() # get the whole text inside the div
        description = " ".join(description_list).strip() # returns proper description, without leading/trailing whitespaces

        # floor & total_floors
        floors_string = response.xpath("//div[contains(text(), 'Етаж:')]/strong/text()").get().strip() # returns e.g. "3-ти от 6"
        floors_list = floors_string.split() # returns ["3-ти", "от", "6"]
        total_floors = int(floors_list[2]) # returns int 6

        actual_floor = floors_list[0] # returns "3-ти"
        actual_floor_list = actual_floor.split("-") # returns ["3", "ти"]
        floor = int(actual_floor_list[0]) # returns int 3

        # title
        title_raw = response.css("div.title::text").get() # returns something like "\n Дава под Наем 1-СТАЕН \n", needs strip
        title = title_raw.strip() # returns "Дава под Наем 1-СТАЕН"

        yield {
            "external_id": external_id,
            "url": response.url,
            "price": price,
            "area": area,
            "description": description,
            "total_floors": total_floors,
            "floor": floor,
        }

