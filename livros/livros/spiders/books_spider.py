import scrapy


class BooksSpider(scrapy.Spider):
    name = "books"
    allowed_domains = ["books.toscrape.com"]
    start_urls = ["https://books.toscrape.com/catalogue/page-1.html"]

    def parse(self, response):
        # Pega todos os livros da página
        livros = response.css("article.product_pod")

        for livro in livros:
            link = livro.css("h3 a::attr(href)").get()
            link_completo = response.urljoin(link)
            yield response.follow(link_completo, self.parse_livro)

        # Segue para a próxima página se existir
        proxima_pagina = response.css("li.next a::attr(href)").get()
        if proxima_pagina:
            yield response.follow(proxima_pagina, self.parse)

    def parse_livro(self, response):
        yield {
            "titulo": response.css("div.product_main h1::text").get(),
            "preco": response.css("p.price_color::text").get(),
            "estoque": response.css("p.instock.availability::text").get().strip(),
            "descricao": response.css("div#product_description ~ p::text").get(),
            "imagem_capa": response.urljoin(response.css("div.item.active img::attr(src)").get())
        }
