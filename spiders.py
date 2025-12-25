import scrapy

class BooksSpider(scrapy.Spider):
    name = "books"
    start_urls = ["https://books.toscrape.com/catalogue/page-1.html"]

    def parse(self, response):
        livros = response.css('article.product_pod')

        for livro in livros:
            titulo = livro.css('h3 a::attr(title)').get()
            preco = livro.css('p.price_color::text').get()
            imagem = livro.css('img::attr(src)').get()
            estoque = livro.css('p.instock.availability::text').getall()
            estoque = "".join(estoque).strip()

            # Monta o link completo da imagem
            imagem = response.urljoin(imagem)

            # Link do detalhe do produto
            link_detalhe = livro.css('h3 a::attr(href)').get()
            link_detalhe = response.urljoin(link_detalhe)

            # Vai para página do livro
            yield response.follow(link_detalhe, callback=self.parse_detalhe, meta={
                'titulo': titulo,
                'preco': preco,
                'imagem': imagem,
                'estoque': estoque
            })

        # Ir para a próxima página (até página 50)
        proxima_pagina = response.css('li.next a::attr(href)').get()
        if proxima_pagina:
            yield response.follow(proxima_pagina, callback=self.parse)

    def parse_detalhe(self, response):
        descricao = response.css('#product_description ~ p::text').get(default="Sem descrição")

        yield {
            'Título': response.meta['titulo'],
            'Preço': response.meta['preco'],
            'Imagem': response.meta['imagem'],
            'Estoque': response.meta['estoque'],
            'Descrição': descricao
        }
