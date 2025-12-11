from django.db import models
from django.utils.text import slugify

class Category(models.Model):
    name = models.CharField("Nome", max_length=60, unique=True)
    slug = models.SlugField(unique=True)

    class Meta:
        verbose_name = "Categoria"
        verbose_name_plural = "Categorias"
        ordering = ["name"]

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        return super().save(*args, **kwargs)


class Size(models.Model):
    label = models.CharField("Tamanho", max_length=8, unique=True)  # P, M, G, 40...

    class Meta:
        verbose_name = "Tamanho"
        verbose_name_plural = "Tamanhos"
        ordering = ["label"]

    def __str__(self):
        return self.label


class Product(models.Model):
    name = models.CharField("Nome", max_length=120)
    slug = models.SlugField(unique=True)
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name="products")
    description = models.TextField("Descrição", blank=True)
    price = models.DecimalField("Preço", max_digits=10, decimal_places=2)
    old_price = models.DecimalField("Preço antigo", max_digits=10, decimal_places=2, null=True, blank=True)
    rating = models.DecimalField("Avaliação", max_digits=3, decimal_places=1, default=4.5)
    active = models.BooleanField("Ativo", default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    sizes = models.ManyToManyField(Size, blank=True, related_name="products")

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.name

    @property
    def discount_percent(self):
        if self.old_price and self.old_price > 0 and self.price < self.old_price:
            pct = 100 * (self.old_price - self.price) / self.old_price
            # arredonda como '20%'
            return f"{int(round(pct, 0))}%"
        return None

    def cover(self):
        img = self.images.order_by("-is_cover", "id").first()
        return img.image.url if img and img.image else None

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        return super().save(*args, **kwargs)


class ProductImage(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="images")
    image = models.ImageField(upload_to="products/%Y/%m/")
    alt_text = models.CharField("Alt", max_length=140, blank=True)
    is_cover = models.BooleanField("Capa", default=False)

    class Meta:
        verbose_name = "Imagem do Produto"
        verbose_name_plural = "Imagens do Produto"
        ordering = ["-is_cover", "id"]

    def __str__(self):
        return f"{self.product.name} ({'capa' if self.is_cover else 'img'})"
