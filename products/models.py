# products/models.py
from django.db import models
from django.utils.text import slugify

class Category(models.Model):
    name = models.CharField("Категория", max_length=100)
    slug = models.SlugField(unique=True, blank=True)

    class Meta:
        verbose_name = "Категория"
        verbose_name_plural = "Категории"

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class Product(models.Model):
    name = models.CharField("Название", max_length=200)
    slug = models.SlugField("URL", unique=True, blank=True)
    description = models.TextField("Описание", blank=True)
    price = models.DecimalField("Цена", max_digits=10, decimal_places=2)
    stock = models.PositiveIntegerField("Остаток", default=0)
    category = models.ForeignKey(Category, on_delete=models.CASCADE, verbose_name="Категория")
    image = models.ImageField("Фото", upload_to="products/", blank=True, null=True)
    is_active = models.BooleanField("Активен", default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    # SEO поля
    meta_title = models.CharField("SEO Title", max_length=200, blank=True)
    meta_description = models.CharField("Meta Description", max_length=300, blank=True)

    class Meta:
        verbose_name = "Товар"
        verbose_name_plural = "Товары"
        ordering = ['-created_at']

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        # SEO: автозаполнение meta, если пусто
        if not self.meta_title:
            self.meta_title = self.name
        if not self.meta_description:
            self.meta_description = f"Купить {self.name} по цене {self.price} руб."
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name