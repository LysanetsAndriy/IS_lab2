from collections import deque
from typing import List, Tuple, Optional, Dict, Set


class RelationPath:
    """
    Клас для представлення шляху зв'язку між двома сутностями
    """

    def __init__(self, start_entity: str, end_entity: str):
        self.start_entity = start_entity
        self.end_entity = end_entity
        self.steps = []  # Список кроків: (сутність_від, тип_зв'язку, сутність_до)
        self.found = False

        # Атрибути для спільних предків:
        self.connection_type = "direct"  # "direct", "transitive", "common_ancestor", "inherited"
        self.common_ancestor = None  # Назва спільного предка (якщо є)
        self.ancestor_relation_type = None  # Тип зв'язку через предка

        # Атрибути для наслідування:
        self.inheritance_ancestor = None  # Предок через якого наслідується зв'язок
        self.inheritance_distance = 0  # Відстань до предка в ієрархії

    def add_step(self, from_entity: str, relation_type: str, to_entity: str):
        """Додає крок до шляху"""
        self.steps.append((from_entity, relation_type, to_entity))

    def set_found(self, found: bool):
        """Встановлює статус знайденого зв'язку"""
        self.found = found

    def get_explanation(self) -> str:
        """Повертає текстове пояснення шляху"""
        if not self.found:
            return f"Зв'язок між '{self.start_entity}' та '{self.end_entity}' не знайдено"

        if not self.steps:
            return f"'{self.start_entity}' та '{self.end_entity}' - це одна сутність"

        # Пояснення для наслідуваних зв'язків
        if hasattr(self, 'connection_type') and self.connection_type == "inherited":
            explanation = f"Зв'язок між '{self.start_entity}' та '{self.end_entity}' через наслідування:\n"

            ancestor = getattr(self, 'inheritance_ancestor', 'невідомий')
            distance = getattr(self, 'inheritance_distance', 0)

            explanation += f"  Наслідується від: '{ancestor}' (відстань: {distance} рівнів)\n"
            for i, (from_ent, rel_type, to_ent) in enumerate(self.steps, 1):
                explanation += f"  {i}. '{from_ent}' {rel_type} '{to_ent}'\n"

            explanation += f"  → Висновок: '{self.start_entity}' наслідує зв'язок part_of з '{self.end_entity}'"
            return explanation.strip()

        # Пояснення для спільних предків
        if hasattr(self, 'connection_type') and self.connection_type == "common_ancestor":
            explanation = f"Зв'язок між '{self.start_entity}' та '{self.end_entity}' через спільного предка:\n"

            ancestor = getattr(self, 'common_ancestor', 'невідомий')
            rel_type = getattr(self, 'ancestor_relation_type', 'невідомий')

            explanation += f"  Спільний предок: '{ancestor}' (зв'язок: {rel_type})\n"
            for i, (from_ent, rel_type, to_ent) in enumerate(self.steps, 1):
                explanation += f"  {i}. '{from_ent}' {rel_type} '{to_ent}'\n"

            return explanation.strip()

        # Стандартне пояснення
        explanation = f"Зв'язок між '{self.start_entity}' та '{self.end_entity}' знайдено:\n"
        for i, (from_ent, rel_type, to_ent) in enumerate(self.steps, 1):
            explanation += f"  {i}. '{from_ent}' {rel_type} '{to_ent}'\n"

        return explanation.strip()

    def get_path_length(self) -> int:
        """Повертає довжину шляху (кількість кроків)"""
        return len(self.steps)


class RelationFinder:
    """
    Клас для пошуку зв'язків між сутностями в базі знань
    """

    def __init__(self, knowledge_base):
        """
        Ініціалізація з базою знань

        Args:
            knowledge_base: Екземпляр класу KnowledgeBase
        """
        self.kb = knowledge_base
        self.relation_types = ['is_a', 'part_of', 'grows_in']

    # ========== ВИЗНАЧЕННЯ ТИПУ СУТНОСТІ ==========
    def get_entity_type(self, entity: str) -> str:
        """
        Динамічно визначає тип сутності

        Returns:
            str: "concrete_plant", "category", "part", "environment", "unknown"
        """
        if not self.kb.entity_exists(entity):
            return "unknown"

        # Перевірка частини
        part_of_relations = self.kb.get_part_of_relations()
        if entity in part_of_relations:
            return "part"

        # Перевірка середовища
        grows_in_relations = self.kb.get_grows_in_relations()
        for plant, environments in grows_in_relations.items():
            if entity in environments:
                return "environment"

        # Перевірка категорії (має нащадків)
        descendants = self.find_all_descendants(entity)
        if descendants:
            return "category"

        return "concrete_plant"

    def _is_concrete_plant(self, entity: str) -> bool:
        """Перевіряє чи є сутність конкретною рослиною"""
        return self.get_entity_type(entity) == "concrete_plant"

    def _filter_concrete_plants(self, entities: List[str]) -> List[str]:
        """Фільтрує тільки конкретні рослини"""
        return [e for e in entities if self._is_concrete_plant(e)]

    def _get_all_plants(self) -> List[str]:
        """Повертає всі конкретні рослини в базі знань"""
        all_entities = self.kb.get_entities()
        return self._filter_concrete_plants(list(all_entities))

        # ========== РОЗШИРЕНІ ЗАПИТИ ==========
    # 1) Знаходить всі рослини певної категорії
    def find_plants_by_category(self, category: str) -> List[str]:
        """
        Знаходить всі рослини певної категорії

        Args:
            category (str): Назва категорії

        Returns:
            List[str]: Список конкретних рослин
        """
        if not self.kb.entity_exists(category):
            return []

        descendants = self.find_all_descendants(category)
        plants = self._filter_concrete_plants(descendants)
        return sorted(plants)

    # 2) Перевіряє чи належить рослина до категорії (з наслідуванням)
    def is_plant_in_category(self, plant: str, category: str) -> bool:
        """
        Перевіряє чи належить рослина до категорії

        Args:
            plant (str): Назва рослини
            category (str): Назва категорії

        Returns:
            bool: True якщо належить
        """
        if not self.kb.entity_exists(plant) or not self.kb.entity_exists(category):
            return False

        # Знаходимо всіх предків plant
        ancestors = self._get_all_ancestors(plant, 'is_a', max_depth=10)
        return category in ancestors

    def get_category_path(self, plant: str, category: str) -> List[str]:
        """
        Повертає шлях від рослини до категорії

        Returns:
            List[str]: Шлях або порожній список
        """
        if not self.is_plant_in_category(plant, category):
            return []

        path = [plant]
        current = plant
        is_a_relations = self.kb.get_is_a_relations()

        while current != category:
            parents = is_a_relations.get(current, [])
            if not parents:
                break
            current = parents[0]
            path.append(current)
            if current == category:
                break

        return path

    # 3) Пошук за середовищем
    def find_plants_in_environment(self, environment: str) -> List[str]:
        """
        Знаходить всі рослини в певному середовищі

        Args:
            environment (str): Назва середовища

        Returns:
            List[str]: Список рослин
        """
        if not self.kb.entity_exists(environment):
            return []

        plants = []
        grows_in_relations = self.kb.get_grows_in_relations()

        for plant, environments in grows_in_relations.items():
            if environment in environments and self._is_concrete_plant(plant):
                plants.append(plant)

        return sorted(plants)

    # 4) Пошук за частинами
    def find_plants_with_part(self, part: str) -> List[str]:
        """
        Знаходить всі рослини з певною частиною (з наслідуванням)

        Args:
            part (str): Назва частини

        Returns:
            List[str]: Список рослин
        """
        if not self.kb.entity_exists(part):
            return []

        plants_set = set()
        part_of_relations = self.kb.get_part_of_relations()

        # Знаходимо всіх прямих "господарів"
        direct_wholes = part_of_relations.get(part, [])

        for whole in direct_wholes:
            # Додаємо якщо це конкретна рослина
            if self._is_concrete_plant(whole):
                plants_set.add(whole)

            # Знаходимо всіх нащадків (вони наслідують частину)
            descendants = self.find_all_descendants(whole)
            concrete_descendants = self._filter_concrete_plants(descendants)
            plants_set.update(concrete_descendants)

        return sorted(list(plants_set))

    # 5) Пошук споріднених об'єктів (siblings)
    def find_related_species(self, entity: str, ancestor_category: str) -> List[str]:
        """
        Знаходить споріднені об'єкти для сутності по вищому класу

        Шукає всі сутності на тому ж рівні ієрархії, що і entity,
        які є нащадками ancestor_category

        Args:
            entity (str): Рослина або категорія
            ancestor_category (str): Вищий клас для пошуку

        Returns:
            List[str]: Список споріднених сутностей на тому ж рівні
        """
        if not self.kb.entity_exists(entity):
            return []

        if not self.kb.entity_exists(ancestor_category):
            return []

        # Перевіряємо чи entity є нащадком ancestor_category
        if not self.is_plant_in_category(entity, ancestor_category):
            return []

        # Визначаємо рівень entity відносно ancestor_category
        entity_level = self._get_hierarchy_level(entity, ancestor_category)

        if entity_level == -1:
            return []

        # Знаходимо всіх нащадків ancestor_category
        all_descendants = self.find_all_descendants(ancestor_category)

        # Фільтруємо тільки тих, що на тому ж рівні
        related = []
        for descendant in all_descendants:
            if descendant != entity:
                descendant_level = self._get_hierarchy_level(descendant, ancestor_category)
                if descendant_level == entity_level:
                    related.append(descendant)

        return sorted(related)

    def _get_hierarchy_level(self, entity: str, ancestor: str) -> int:
        """
        Визначає рівень сутності в ієрархії відносно предка

        Args:
            entity (str): Сутність
            ancestor (str): Предок

        Returns:
            int: Рівень (1, 2, 3...) або -1 якщо не є нащадком
        """
        if entity == ancestor:
            return 0

        # Шукаємо шлях від entity до ancestor
        path = self.get_category_path(entity, ancestor)

        if not path:
            return -1

        return len(path) - 1

    # ========== ПОШУК ПРЯМИХ ЗВ'ЯЗКІВ ==========

    def find_direct_relation(self, entity1: str, entity2: str, include_inheritance: bool = True) -> RelationPath:
        """
        Шукає прямий зв'язок між двома сутностями (включно з наслідуваними)

        Args:
            entity1 (str): Перша сутність
            entity2 (str): Друга сутність
            include_inheritance (bool): Включати наслідувані зв'язки

        Returns:
            RelationPath: Об'єкт з результатом пошуку
        """
        path = RelationPath(entity1, entity2)

        # Перевірка існування сутностей
        if not self._validate_entities(entity1, entity2):
            return path

        # Перевірка прямого зв'язку в кожному типі відношень
        for relation_type in self.relation_types:
            if self._has_direct_relation(entity1, entity2, relation_type):
                path.add_step(entity1, relation_type, entity2)
                path.set_found(True)
                path.connection_type = "direct"
                return path

        # Якщо прямий зв'язок не знайдено і дозволено наслідування
        if include_inheritance:
            # Перевіряємо наслідуваний part_of зв'язок
            inherited_path = self.find_inherited_part_of_relation(entity1, entity2)
            if inherited_path.found:
                return inherited_path

        return path

    def _has_direct_relation(self, entity1: str, entity2: str, relation_type: str) -> bool:
        """Перевіряє чи є прямий зв'язок певного типу"""
        relations_dict = self._get_relations_dict(relation_type)
        return entity2 in relations_dict.get(entity1, [])

    # ========== ПОШУК ТРАНЗИТИВНИХ ЗВ'ЯЗКІВ ==========

    def find_transitive_relation(self, entity1: str, entity2: str, max_depth: int = 10,
                                 include_inheritance: bool = True) -> RelationPath:
        """
        Шукає транзитивний зв'язок між двома сутностями

        Args:
            entity1 (str): Початкова сутність
            entity2 (str): Цільова сутність
            max_depth (int): Максимальна глибина пошуку
            include_inheritance (bool): Включати наслідувані зв'язки

        Returns:
            RelationPath: Об'єкт з результатом пошуку
        """
        path = RelationPath(entity1, entity2)

        # Перевірка існування сутностей
        if not self._validate_entities(entity1, entity2):
            return path

        # Якщо це одна і та ж сутність
        if entity1 == entity2:
            path.set_found(True)
            return path

        # BFS для пошуку найкоротшого шляху
        queue = deque([(entity1, [])])  # (поточна_сутність, шлях_до_неї)
        visited = set([entity1])

        while queue and len(queue[0][1]) < max_depth:
            current_entity, current_path = queue.popleft()

            # Перевіряємо всі можливі зв'язки з поточної сутності
            for relation_type in self.relation_types:
                # Отримуємо прямі зв'язки
                direct_relations = self._get_relations_dict(relation_type).get(current_entity, [])

                # Додаємо наслідувані part_of зв'язки якщо дозволено
                if include_inheritance and relation_type == 'part_of':
                    inherited_relations = self._get_inherited_part_of_relations(current_entity)
                    direct_relations = list(set(direct_relations + inherited_relations))

                for related_entity in direct_relations:
                    if related_entity not in visited:
                        new_path = current_path + [(current_entity, relation_type, related_entity)]

                        # Якщо знайшли цільову сутність
                        if related_entity == entity2:
                            for step in new_path:
                                path.add_step(step[0], step[1], step[2])
                            path.set_found(True)
                            return path

                        # Додаємо до черги для подальшого пошуку
                        visited.add(related_entity)
                        queue.append((related_entity, new_path))

        return path

    def _get_inherited_part_of_relations(self, entity: str) -> List[str]:
        """
        Повертає список сутностей, частиною яких entity є через наслідування

        Args:
            entity (str): Сутність-частина

        Returns:
            List[str]: Список сутностей-цілих через наслідування
        """
        inherited_wholes = []
        part_of_relations = self.kb.get_part_of_relations()

        # Знаходимо всіх прямих "цілих" для entity
        direct_wholes = part_of_relations.get(entity, [])

        # Для кожного прямого "цілого" знаходимо його нащадків
        for direct_whole in direct_wholes:
            descendants = self.find_all_descendants(direct_whole)
            inherited_wholes.extend(descendants)

        return inherited_wholes

    # ========== ДОПОМІЖНІ МЕТОДИ ДЛЯ ЗВОРОТНОГО ПОШУКУ ==========

    def _invert_path(self, path: RelationPath, entity1: str, entity2: str) -> RelationPath:
        """
        Інвертує знайдений шлях для зворотного пошуку

        Args:
            path (RelationPath): Оригінальний шлях
            entity1 (str): Початкова сутність нового шляху
            entity2 (str): Кінцева сутність нового шляху

        Returns:
            RelationPath: Інвертований шлях
        """
        inverted_path = RelationPath(entity1, entity2)

        # Інвертуємо кроки у зворотному порядку
        for step in reversed(path.steps):
            from_ent, rel_type, to_ent = step
            inverted_path.add_step(to_ent, f"reverse_{rel_type}", from_ent)

        inverted_path.set_found(True)
        return inverted_path

    # ========== УНІВЕРСАЛЬНИЙ ПОШУК ==========

    def find_any_relation(self, entity1: str, entity2: str) -> RelationPath:
        """
        Універсальний пошук будь-якого зв'язку між сутностями
        Спочатку шукає прямий, потім транзитивний, потім зворотний транзитивний

        Args:
            entity1 (str): Перша сутність
            entity2 (str): Друга сутність

        Returns:
            RelationPath: Об'єкт з результатом пошуку
        """
        # 1. Пошук прямого зв'язку
        direct_path = self.find_direct_relation(entity1, entity2)
        if direct_path.found:
            return direct_path

        # 2. Пошук транзитивного зв'язку
        transitive_path = self.find_transitive_relation(entity1, entity2)
        if transitive_path.found:
            return transitive_path

        # 3. Пошук транзитивного зв'язку у зворотному напрямку
        reverse_transitive = self.find_transitive_relation(entity2, entity1)
        if reverse_transitive.found:
            return self._invert_path(reverse_transitive, entity1, entity2)

        # Нічого не знайдено
        return RelationPath(entity1, entity2)

    # ========== ДОПОМІЖНІ МЕТОДИ ==========

    def _validate_entities(self, entity1: str, entity2: str) -> bool:
        """Перевіряє чи існують обидві сутності в базі знань"""
        if not self.kb.entity_exists(entity1):
            print(f"Помилка: сутність '{entity1}' не існує в базі знань")
            return False

        if not self.kb.entity_exists(entity2):
            print(f"Помилка: сутність '{entity2}' не існує в базі знань")
            return False

        return True

    def _get_relations_dict(self, relation_type: str) -> Dict:
        """Повертає словник відношень для певного типу"""
        if relation_type == 'is_a':
            return self.kb.get_is_a_relations()
        elif relation_type == 'part_of':
            return self.kb.get_part_of_relations()
        elif relation_type == 'grows_in':
            return self.kb.get_grows_in_relations()
        else:
            return {}

    # ========== ПОШУК НАСЛІДУВАНИХ ЗВ'ЯЗКІВ ==========

    def find_inherited_part_of_relation(self, part: str, whole: str) -> RelationPath:
        """
        Шукає part_of зв'язок через наслідування по ієрархії is_a

        Логіка: якщо part part_of ancestor і whole is_a ancestor
        то part part_of whole (наслідування)

        Args:
            part (str): Частина
            whole (str): Ціле

        Returns:
            RelationPath: Об'єкт з результатом пошуку
        """
        path = RelationPath(part, whole)

        # Перевірка існування сутностей
        if not self._validate_entities(part, whole):
            return path

        # Знаходимо всіх предків whole по ієрархії is_a
        ancestors = self._get_all_ancestors(whole, 'is_a', max_depth=10)
        part_of_relations = self.kb.get_part_of_relations()

        # Перевіряємо чи part є частиною якогось предка whole
        for ancestor, distance in ancestors.items():
            if ancestor in part_of_relations.get(part, []):
                # Знайшли наслідуваний зв'язок!
                path.add_step(part, 'part_of', ancestor)
                ancestor_path = self.find_any_relation(whole, ancestor)
                for step in ancestor_path.steps:
                    path.add_step(step[0], step[1], step[2])

                path.set_found(True)
                path.connection_type = "inherited"
                path.inheritance_ancestor = ancestor
                path.inheritance_distance = distance
                return path

        return path

    def has_inherited_part_of_relation(self, part: str, whole: str) -> bool:
        """
        Швидка перевірка чи існує наслідуваний part_of зв'язок

        Args:
            part (str): Частина
            whole (str): Ціле

        Returns:
            bool: True якщо зв'язок існує (прямий або наслідуваний)
        """
        # Спочатку перевіряємо прямий зв'язок
        if self.kb.has_part_of_relation(part, whole):
            return True

        # Перевіряємо наслідуваний зв'язок
        inherited_path = self.find_inherited_part_of_relation(part, whole)
        return inherited_path.found

    def find_all_descendants(self, parent_entity: str) -> List[str]:
        """
        Знаходить всіх нащадків сутності в ієрархії is_a

        Args:
            parent_entity (str): Батьківська сутність

        Returns:
            List[str]: Список всіх нащадків
        """
        if not self.kb.entity_exists(parent_entity):
            return []

        descendants = []
        is_a_relations = self.kb.get_is_a_relations()

        # Пошук всіх сутностей, які мають is_a зв'язок з parent_entity
        for entity, parents in is_a_relations.items():
            if parent_entity in parents:
                descendants.append(entity)
                # Рекурсивно знаходимо нащадків нащадків
                descendants.extend(self.find_all_descendants(entity))

        return list(set(descendants))  # Усуваємо дублікати

    def _get_all_ancestors(self, entity: str, relation_type: str, max_depth: int) -> Dict[str, int]:
        """
        Знаходить всіх предків сутності з їх відстанями

        Args:
            entity (str): Сутність для пошуку предків
            relation_type (str): Тип зв'язку
            max_depth (int): Максимальна глибина

        Returns:
            Dict[str, int]: Словник {предок: відстань}
        """
        ancestors = {}
        relations_dict = self._get_relations_dict(relation_type)

        # BFS для пошуку всіх предків
        queue = deque([(entity, 0)])  # (сутність, відстань)
        visited = set([entity])

        while queue:
            current_entity, distance = queue.popleft()

            if distance >= max_depth:
                continue

            # Перевіряємо всіх батьків поточної сутності
            for parent in relations_dict.get(current_entity, []):
                if parent not in visited:
                    visited.add(parent)
                    ancestors[parent] = distance + 1
                    queue.append((parent, distance + 1))

        return ancestors

    def find_all_components(self, whole_entity: str) -> List[str]:
        """
        Знаходить всі компоненти сутності (part_of відношення)

        Args:
            whole_entity (str): Ціла сутність

        Returns:
            List[str]: Список всіх компонентів
        """
        if not self.kb.entity_exists(whole_entity):
            return []

        components = []
        part_of_relations = self.kb.get_part_of_relations()

        # Пошук всіх сутностей, які є частинами whole_entity
        for part, wholes in part_of_relations.items():
            if whole_entity in wholes:
                components.append(part)
                # Рекурсивно знаходимо компоненти компонентів
                components.extend(self.find_all_components(part))

        return list(set(components))  # Усуваємо дублікати

