
class KnowledgeBase:
    def __init__(self):
        # All entities set
        self.entities = set()

        # Dictionaries to hold different types of relationships
        # Key: entity, Value: list of related entities
        self.is_a_relations = {}  # X is_a Y (hierarchical relationships)
        self.part_of_relations = {}  # X part_of Y (structural relationships)
        self.grows_in_relations = {}  # X grows_in Y (environmental relationships)

    def add_entity(self, entity_name):
        if entity_name in self.entities:
            print(f"Сутність '{entity_name}' вже існує в базі знань")
            return False

        self.entities.add(entity_name)
        print(f"Додано сутність: '{entity_name}'")
        return True

    def add_entities(self, entity_list):
        for entity in entity_list:
            self.add_entity(entity)

    def add_is_a_relation(self, child, parent):
        return self._add_relation(child, parent, self.is_a_relations, "is_a")

    def add_part_of_relation(self, part, whole):
        return self._add_relation(part, whole, self.part_of_relations, "part_of")

    def add_grows_in_relation(self, plant, environment):
        return self._add_relation(plant, environment, self.grows_in_relations, "grows_in")

    def _add_relation(self, from_entity, to_entity, relation_dict, relation_type):
        """
        Приватний метод для додавання зв'язку до відповідного словника

        Args:
            from_entity (str): Сутність "від"
            to_entity (str): Сутність "до"
            relation_dict (dict): Словник відношень
            relation_type (str): Тип відношення для логування

        Returns:
            bool: True якщо додано успішно
        """
        # Перевірка існування сутностей
        if from_entity not in self.entities:
            print(f"Помилка: сутність '{from_entity}' не існує в базі знань")
            return False

        if to_entity not in self.entities:
            print(f"Помилка: сутність '{to_entity}' не існує в базі знань")
            return False

        # Ініціалізація списку якщо потрібно
        if from_entity not in relation_dict:
            relation_dict[from_entity] = []

        # Перевірка на дублікати
        if to_entity in relation_dict[from_entity]:
            print(f"Зв'язок '{from_entity}' {relation_type} '{to_entity}' вже існує")
            return False

        # Додавання зв'язку
        relation_dict[from_entity].append(to_entity)
        print(f"Додано зв'язок: '{from_entity}' {relation_type} '{to_entity}'")
        return True

    def get_entities(self):
        return self.entities.copy()

    def get_is_a_relations(self, entity=None):
        if entity is None:
            return self.is_a_relations.copy()
        return self.is_a_relations.get(entity, []).copy()

    def get_part_of_relations(self, entity=None):
        if entity is None:
            return self.part_of_relations.copy()
        return self.part_of_relations.get(entity, []).copy()

    def get_grows_in_relations(self, entity=None):
        if entity is None:
            return self.grows_in_relations.copy()
        return self.grows_in_relations.get(entity, []).copy()

    def entity_exists(self, entity):
        return entity in self.entities

    def has_is_a_relation(self, child, parent):
        return parent in self.is_a_relations.get(child, [])

    def has_part_of_relation(self, part, whole):
        return whole in self.part_of_relations.get(part, [])

    def has_grows_in_relation(self, plant, environment):
        return environment in self.grows_in_relations.get(plant, [])

    def print_all_entities(self):
        print(f"\nВсі сутності ({len(self.entities)}):")
        for entity in sorted(self.entities):
            print(f"  - {entity}")

    def print_all_relations(self):
        print("\n=== ВСІ ВІДНОШЕННЯ ===")

        print(f"\nВідношення is_a ({len(self.is_a_relations)}):")
        for child, parents in self.is_a_relations.items():
            for parent in parents:
                print(f"  {child} is_a {parent}")

        print(f"\nВідношення part_of ({len(self.part_of_relations)}):")
        for part, wholes in self.part_of_relations.items():
            for whole in wholes:
                print(f"  {part} part_of {whole}")

        print(f"\nВідношення grows_in ({len(self.grows_in_relations)}):")
        for plant, environments in self.grows_in_relations.items():
            for environment in environments:
                print(f"  {plant} grows_in {environment}")

    def get_statistics(self):
        is_a_count = sum(len(relations) for relations in self.is_a_relations.values())
        part_of_count = sum(len(relations) for relations in self.part_of_relations.values())
        grows_in_count = sum(len(relations) for relations in self.grows_in_relations.values())

        return {
            'entities': len(self.entities),
            'is_a_relations': is_a_count,
            'part_of_relations': part_of_count,
            'grows_in_relations': grows_in_count,
            'total_relations': is_a_count + part_of_count + grows_in_count
        }

    def print_statistics(self):
        stats = self.get_statistics()
        print(f"\n=== СТАТИСТИКА БАЗИ ЗНАНЬ ===")
        print(f"Сутностей: {stats['entities']}")
        print(f"Відношень is_a: {stats['is_a_relations']}")
        print(f"Відношень part_of: {stats['part_of_relations']}")
        print(f"Відношень grows_in: {stats['grows_in_relations']}")
        print(f"Всього відношень: {stats['total_relations']}")


