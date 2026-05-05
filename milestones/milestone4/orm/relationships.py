# relations.py
#
# Simple ORM relationships for the project.
# Supports:
#   - one-to-many lookups, example: user.recipes
#   - many-to-one lookups, example: recipe.user
#   - lazy loading with a small per-instance cache


class Relation:
    def __init__(
        self,
        model_name,
        foreign_key,
        local_key=None,
        backreference=None,
        lazy_load=True,
        many=True
    ):
        self.model_name = model_name
        self.foreign_key = foreign_key
        self.local_key = local_key
        self.backreference = backreference
        self.lazy_load = lazy_load
        self.many = many

        self.attribute_name = None
        self.owner = None

    def __set_name__(self, owner, name):
        self.owner = owner
        self.attribute_name = name

        if self.local_key is None:
            self.local_key = owner.primary_key()

    def __get__(self, instance, owner):
        if instance is None:
            return self

        cache = Cache(self.attribute_name)

        if self.lazy_load and cache.has_model(instance):
            return cache.get_model(instance)

        related = self.load(instance)

        if self.lazy_load:
            cache.add_model(instance, related)

        return related

    def load(self, instance):
        target_model = self.get_model_class(instance)

        if target_model is None:
            return [] if self.many else None

        local_value = getattr(instance, self.local_key, None)

        if local_value is None:
            return [] if self.many else None

        results = target_model.query(**{
            self.foreign_key: local_value
        })

        related = results if self.many else (results[0] if results else None)

        if self.backreference:
            if self.many:
                for obj in related:
                    setattr(obj, self.backreference, instance)
            elif related is not None:
                setattr(related, self.backreference, instance)

        return related

    def get_model_class(self, instance):
        if hasattr(instance, "resolve_model"):
            return instance.resolve_model(self.model_name)

        try:
            import models.models as model_module
        except ImportError:
            import models as model_module

        return getattr(model_module, self.model_name, None)


class BackReference:
    def __init__(self, model_name, foreign_key, lazy_load=True):
        self.model_name = model_name
        self.foreign_key = foreign_key
        self.lazy_load = lazy_load
        self.attribute_name = None

    def __set_name__(self, owner, name):
        self.attribute_name = name

    def __get__(self, instance, owner):
        if instance is None:
            return self

        cache = Cache(self.attribute_name)

        if self.lazy_load and cache.has_model(instance):
            return cache.get_model(instance)

        related = self.load(instance)

        if self.lazy_load:
            cache.add_model(instance, related)

        return related

    def load(self, instance):
        target_model = self.get_model_class(instance)

        if target_model is None:
            return None

        foreign_value = getattr(instance, self.foreign_key, None)

        if foreign_value is None:
            return None

        return target_model.get(foreign_value)

    def get_model_class(self, instance):
        if hasattr(instance, "resolve_model"):
            return instance.resolve_model(self.model_name)

        try:
            import models.models as model_module
        except ImportError:
            import models as model_module

        return getattr(model_module, self.model_name, None)


class Cache:
    def __init__(self, attribute_name):
        self.cache_name = f"_{attribute_name}_cache"

    def add_model(self, instance, obj):
        setattr(instance, self.cache_name, obj)

    def get_model(self, instance):
        return getattr(instance, self.cache_name)

    def has_model(self, instance):
        return hasattr(instance, self.cache_name)