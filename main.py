from knowledge_base import KnowledgeBase
from relations import *
from fill_database import create_plant_knowledge_base

class QueryInterface:

    def __init__(self, relation_finder, show_path=True):
        self.finder = relation_finder
        self.show_path = show_path
        self.kb = relation_finder.kb

    def print_help(self):
        """Виводить довідку по командах"""
        print("\n" + "=" * 50)
        print("ДОВІДКА ПО КОМАНДАХ:")
        print("=" * 50)
        print("• Для пошуку зв'язку - введіть дві сутності через пробіл")
        print("  Приклад: Дуб Рослина")
        print()
        print("• Спеціальні команди:")
        print("  help             - показати цю довідку")
        print("  list             - показати всі сутності")
        print("  stats            - показати статистику бази знань")
        print("  relations        - показати всі відношення")
        print("  query            - меню розширених запитів")
        print("  exit             - вийти з програми")
        print("=" * 50)

    def print_entities(self):
        entities = sorted(self.kb.get_entities())
        print(f"\nВсі сутності в базі знань ({len(entities)}):")
        print("-" * 40)
        for i, entity in enumerate(entities, 1):
            print(f"{i:2d}. {entity}")
        print("-" * 40)

    def process_query(self, entity1: str, entity2: str):
        print(f"\nПошук зв'язку: '{entity1}' ↔ '{entity2}'")
        print("-" * 50)

        # Перевірка існування сутностей
        if not self.kb.entity_exists(entity1):
            print(f"Сутність '{entity1}' не знайдена в базі знань")
            return

        if not self.kb.entity_exists(entity2):
            print(f"Сутність '{entity2}' не знайдена в базі знань")
            return

        # Пошук зв'язку
        path = self.finder.find_any_relation(entity1, entity2)

        # Виведення результату
        if path.found:
            print(f"Зв'язок знайдено.")
            if path.get_path_length() > 0:
                print(f"Довжина шляху: {path.get_path_length()} кроків")
                print(f"Деталі шляху:")
                for i, (from_ent, rel_type, to_ent) in enumerate(path.steps, 1):
                    print(f"   {i}. '{from_ent}' {rel_type} '{to_ent}'")
            elif path.get_path_length() == 0:
                print("Це одна і та ж сутність")
        else:
            print(f"Зв'язок не знайдено.")
            print(f"Між '{entity1}' та '{entity2}' немає прямого чи непрямого зв'язку")

    # ========== РОЗШИРЕНІ ЗАПИТИ ==========

    def show_query_menu(self):
        """Показує меню розширених запитів"""
        print("\n" + "=" * 50)
        print("РОЗШИРЕНІ ЗАПИТИ")
        print("=" * 50)
        print("1. Пошук за категорією")
        print("2. Перевірка належності до категорії")
        print("3. Пошук за середовищем")
        print("4. Пошук за частинами")
        print("5. Споріднені види")
        print("0. Повернутись")
        print("=" * 50)

        choice = input("Ваш вибір: ").strip()

        if choice == '1':
            self.query_by_category()
        elif choice == '2':
            self.query_check_category()
        elif choice == '3':
            self.query_by_environment()
        elif choice == '4':
            self.query_by_part()
        elif choice == '5':
            self.query_siblings()
        elif choice == '0':
            return
        else:
            print("Невірний вибір")

    def query_by_category(self):
        """Запит: пошук за категорією"""
        print("\n" + "=" * 50)
        print("ПОШУК ЗА КАТЕГОРІЄЮ")
        print("=" * 50)

        category = input("Введіть назву категорії: ").strip()
        if not category:
            return

        if not self.kb.entity_exists(category):
            print(f"Категорія '{category}' не існує")
            return

        plants = self.finder.find_plants_by_category(category)

        if plants:
            print(f"\nЗнайдено {len(plants)} рослин(и) у категорії '{category}':")
            for i, plant in enumerate(plants, 1):
                print(f"  {i}. {plant}")
        else:
            print(f"\nУ категорії '{category}' не знайдено конкретних рослин")

    def query_check_category(self):
        """Запит: перевірка належності"""
        print("\n" + "=" * 50)
        print("ПЕРЕВІРКА НАЛЕЖНОСТІ ДО КАТЕГОРІЇ")
        print("=" * 50)

        plant = input("Введіть назву рослини: ").strip()
        category = input("Введіть назву категорії: ").strip()

        if not plant or not category:
            return

        if not self.kb.entity_exists(plant):
            print(f"Рослина '{plant}' не існує")
            return

        if not self.kb.entity_exists(category):
            print(f"Категорія '{category}' не існує")
            return

        result = self.finder.is_plant_in_category(plant, category)

        if result:
            path = self.finder.get_category_path(plant, category)
            print(f"\nТак, '{plant}' належить до '{category}'")
            print(f"Шлях: {' → '.join(path)}")
        else:
            print(f"\nНі, '{plant}' НЕ належить до '{category}'")

    def query_by_environment(self):
        """Запит: пошук за середовищем"""
        print("\n" + "=" * 50)
        print("ПОШУК ЗА СЕРЕДОВИЩЕМ")
        print("=" * 50)

        environment = input("Введіть назву середовища (Ліс/Сад/Поле): ").strip()
        if not environment:
            return

        if not self.kb.entity_exists(environment):
            print(f"Середовище '{environment}' не існує")
            return

        plants = self.finder.find_plants_in_environment(environment)

        if plants:
            print(f"\nЗнайдено {len(plants)} рослин(и), що ростуть у '{environment}':")
            for i, plant in enumerate(plants, 1):
                print(f"  {i}. {plant}")
        else:
            print(f"\nУ '{environment}' не знайдено рослин")

    def query_by_part(self):
        """Запит: пошук за частинами"""
        print("\n" + "=" * 50)
        print("ПОШУК ЗА ЧАСТИНАМИ")
        print("=" * 50)

        part = input("Введіть назву частини (Корінь/Стебло/Листя/Голки/Квітка/Плід/Насіння): ").strip()
        if not part:
            return

        if not self.kb.entity_exists(part):
            print(f"Частина '{part}' не існує")
            return

        plants = self.finder.find_plants_with_part(part)

        if plants:
            print(f"\nЗнайдено {len(plants)} рослин(и) з частиною '{part}':")
            for i, plant in enumerate(plants, 1):
                print(f"  {i}. {plant}")
        else:
            print(f"\nНе знайдено рослин з частиною '{part}'")

    def query_siblings(self):
        """Запит: споріднені види по вищому класу"""
        print("\n" + "=" * 50)
        print("СПОРІДНЕНІ ВИДИ ПО ВИЩОМУ КЛАСУ")
        print("=" * 50)

        entity = input("Введіть назву рослини або категорії: ").strip()
        ancestor = input("Введіть вищий клас для пошуку: ").strip()

        if not entity or not ancestor:
            return

        if not self.kb.entity_exists(entity):
            print(f"Сутність '{entity}' не існує")
            return

        if not self.kb.entity_exists(ancestor):
            print(f"Клас '{ancestor}' не існує")
            return

        # Перевіряємо чи entity є нащадком ancestor
        if not self.finder.is_plant_in_category(entity, ancestor):
            print(f"\n'{entity}' не є нащадком '{ancestor}'")
            return

        siblings = self.finder.find_related_species(entity, ancestor)

        if siblings:
            level = self.finder._get_hierarchy_level(entity, ancestor)
            print(f"\nСпоріднені об'єкти з '{entity}' по класу '{ancestor}':")
            print(f"Рівень ієрархії: {level}")
            print(f"Знайдено: {len(siblings)} об'єкт(ів)\n")
            for i, sibling in enumerate(siblings, 1):
                sibling_type = self.finder.get_entity_type(sibling)
                type_label = "рослина" if sibling_type == "concrete_plant" else "категорія"
                print(f"  {i}. {sibling} ({type_label})")
        else:
            print(f"\nНе знайдено споріднених об'єктів для '{entity}' по класу '{ancestor}'")

    def process_command(self, command: str) -> bool:
        cmd_parts = command.lower().strip().split()

        if not cmd_parts:
            return True

        cmd = cmd_parts[0]

        # Команди виходу
        if cmd in ['exit']:
            return False

        # Довідка
        elif cmd in ['help']:
            self.print_help()

        # Список сутностей
        elif cmd in ['list']:
            self.print_entities()

        # Статистика
        elif cmd == 'stats':
            self.kb.print_statistics()

        # Всі відношення
        elif cmd == 'relations':
            self.kb.print_all_relations()

        elif cmd in ['query']:
            self.show_query_menu()

        # Невідома команда
        else:
            print(f"Невідома команда: '{cmd}'")
            print("Введіть 'help' для списку доступних команд")

        return True

    def parse_input(self, user_input: str):
        user_input = user_input.strip()

        if not user_input:
            return False, None, None

        parts = user_input.split()

        # Якщо одне слово - це команда
        if len(parts) == 1:
            return False, parts[0], None

        # Якщо два слова - це запит про зв'язок
        elif len(parts) == 2:
            return True, parts[0], parts[1]

        # Якщо більше двох слів - невідома команда
        else:
            return False, None, None

    def run(self):
        print("=" * 55)
        print("Введіть дві сутності через пробіл для пошуку зв'язку")
        print("Або введіть 'help' для списку команд")
        print("=" * 55)

        while True:
            try:
                # Отримання введення від користувача
                user_input = input("\nЗапит: ").strip()

                # Пропускаємо порожні рядки
                if not user_input:
                    continue

                # Парсинг введення
                is_query, param1, param2 = self.parse_input(user_input)

                if is_query:
                    # Обробка запиту про зв'язок
                    self.process_query(param1, param2)
                else:
                    # Обробка команди
                    should_continue = self.process_command(param1)
                    if not should_continue:
                        break

            except KeyboardInterrupt:
                break
            except Exception as e:
                print(f"Виникла помилка: {e}")
                print("Спробуйте ще раз або введіть 'help'")


# Приклад використання
if __name__ == "__main__":
    # Створення тестової бази знань
    kb = KnowledgeBase()

    create_plant_knowledge_base(kb)

    # Створення пошуковика та інтерфейсу
    finder = RelationFinder(kb)
    interface = QueryInterface(finder, show_path=True)

    # Запуск інтерфейсу
    interface.run()