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
        
        # external_id
        url_parts = response.url.split("-") # response.url returns the page's url, split() splits the string into a list
        external_id = url_parts[1] # second element of the list is our ID of the sale/obiava

        # url
        url = response.url # returns page's url
        
        # price
        try:
            price_string = response.css("div.cena::text").get() # returns something like "\n  890 €", needs strip, replace, strip again
            price = float(price_string.strip().replace("€", "").strip()) # cleans the price string, converts it into float
        except:
            price = None

        # area_sqm
        try:
            area_string = response.xpath("//div[contains(text(), 'Площ:')]/strong/text()").get() # returns something like " 50 m", needs strip, replace, strip again
            area_sqm = float(area_string.strip().replace("m", "").strip()) # cleans the area string, converts it into float
        except:
            area_sqm = None

        # description
        try:
            description_list = response.css("div.text ::text").getall() # get the whole text inside the div
            description = " ".join(description_list).strip() # returns proper description, without leading/trailing whitespaces
        except:
            description = None

        # floor & total_floors
        try:
            floors_string = response.xpath("//div[contains(text(), 'Етаж:')]/strong/text()").get().strip() # returns e.g. "3-ти от 6"
            floors_list = floors_string.split() # returns ["3-ти", "от", "6"]
            total_floors = int(floors_list[2]) # returns int 6

            actual_floor = floors_list[0] # returns "3-ти"
            actual_floor_list = actual_floor.split("-") # returns ["3", "ти"]
            floor = int(actual_floor_list[0]) # returns int 3
        except:
            total_floors = None
            floor = None

        # title & property_type
        try:
            title_raw = response.css("div.title::text").get() # returns something like "\n Дава под Наем 1-СТАЕН \n", needs strip
            title = title_raw.strip() # returns "Дава под Наем 1-СТАЕН"

            title_list = title.split("Наем") # returns ["Дава под ", " 1-СТАЕН"]
            property_type = title_list[1].strip() # returns (cleaned) "1-СТАЕН"
        except:
            title = None
            property_type = None

        # rooms
        try:
            rooms_list = property_type.split("-") # returns ["1", "СТАЕН"] or ["МНОГОСТАЕН"] or ["МЕЗОНЕТ"], I need to check first element with isdigit()
            rooms_first_el = rooms_list[0] # returns "1", "2", ..., or "МНОГОСТАЕН", or "МЕЗОНЕТ"
        
            if rooms_first_el.isdigit():
                rooms = int(rooms_first_el) # returns e.g. 1
            else: # Многостаен or Мезонет
                rooms = None # we don't know the exact number, NULL in Postgres
        except:
            rooms = None
        

        # currency
        currency = "EUR" # hardcoded since the price is in EUR

        # neighbourhood
        try:
            nbh_string = response.css("div.location::text").get() # returns e.g. "\n град София, Манастирски ливади \n"
            nbh_list = nbh_string.strip().split(",") # returns ["град София", " Манастирски ливади"]
            neighbourhood = nbh_list[1].strip() # returns "Манастирски ливади"
        except:
            neighbourhood = None

        # images for listing_images table in database

        try:
            images_list = response.css("img[alt*='малка снимка']::attr(src)").getall() # gets all images for a listing
            image_urls = []
            for link in images_list:
                image_urls.append("https:" + link)
        except:
            image_urls = None


        yield {
            "external_id": external_id,
            "url": url,
            "price": price,
            "area_sqm": area_sqm,
            "description": description,
            "total_floors": total_floors,
            "floor": floor,
            "title": title,
            "property_type": property_type,
            "rooms": rooms,
            "currency": currency,
            "neighbourhood": neighbourhood,
            "image_urls": image_urls # yielding a list of images urls, needs extraction of each url for database storage
        }

