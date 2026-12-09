# Ansible Collection - my_own_namespace.yandex_cloud_elk

# my_own_namespace.yandex_cloud_elk

Коллекция Ansible для управления ресурсами Yandex Cloud ELK. Содержит модули
и роли для создания и настройки конфигурационных файлов на целевых хостах.

## Состав коллекции

### Модули

| Модуль | Описание |
| :--- | :--- |
| [`my_own_module`](plugins/modules/my_own_module.py) | Создаёт текстовый файл с заданным содержимым. Идемпотентен, поддерживает check mode. |

### Роли

| Роль | Описание |
| :--- | :--- |
| [`my_test_role`](roles/my_test_role/) | Тестовая роль, создающая файл с заданным содержимым через модуль `my_own_module`. |

## Требования

- **Ansible Core:** `>= 2.14`
- **Python:** `>= 3.9` на управляемых хостах
- Целевая ОС: Linux/Unix (модуль использует стандартные POSIX-вызовы для работы с файлами)

## Установка

### Из исходного кода (для разработки)

Склонируйте репозиторий и разместите коллекцию в директории, которую Ansible
сканирует по умолчанию:

```bash
mkdir -p ./collections/ansible_collections/my_own_namespace
git clone <repo-url> ./collections/ansible_collections/my_own_namespace/yandex_cloud_elk
```

Структура директорий должна быть строго такой:

```text
collections/
└── ansible_collections/
    └── my_own_namespace/
        └── yandex_cloud_elk/
            ├── galaxy.yml
            ├── plugins/
            └── roles/
```

## Использование

### Модуль `my_own_module`

Создаёт файл по указанному пути с заданным содержимым. Если файл уже существует
с тем же содержимым — изменения не вносятся (`changed=false`).

#### Параметры

| Параметр | Тип | Обязательный | Описание |
| :--- | :--- | :---: | :--- |
| `path` | `path` | ✅ | Абсолютный путь к создаваемому файлу. Родительская директория должна существовать. |
| `content` | `str` | ✅ | Содержимое, записываемое в файл. |

#### Возвращаемые значения

| Ключ | Тип | Описание |
| :--- | :--- | :--- |
| `path` | `str` | Абсолютный путь к файлу. |
| `content` | `str` | Содержимое, записанное в файл. |
| `changed` | `bool` | Признак того, что файл был создан или изменён. |

#### Пример вызова

```yaml
- name: Создать файл с приветствием
  my_own_namespace.yandex_cloud_elk.my_own_module:
    path: /tmp/hello.txt
    content: "hello world\n"
```

### Роль `my_test_role`

Роль создаёт файл, используя модуль `my_own_module`. Путь и содержимое
настраиваются через переменные.

#### Переменные роли

| Переменная | Значение по умолчанию | Описание |
| :--- | :--- | :--- |
| `my_test_path` | `/tmp/ansible_my_test_default.txt` | Абсолютный путь к создаваемому файлу. |
| `my_test_content` | `default content\nHello World` | Содержимое файла. |

#### Пример плейбука

```yaml
---
- name: Демонстрация работы роли my_test_role
  hosts: localhost
  gather_facts: false
  vars:
    my_test_path: /tmp/my_custom_file.txt
    my_test_content: |
      custom content
      from playbook
  roles:
    - my_own_namespace.yandex_cloud_elk.my_test_role
```

Или через `import_role` с полным именем (FQCN):

```yaml
---
- name: Демонстрация работы роли через import_role
  hosts: localhost
  gather_facts: false
  tasks:
    - name: Импортировать роль из коллекции
      ansible.builtin.import_role:
        name: my_own_namespace.yandex_cloud_elk.my_test_role
```

## Лицензия

Коллекция распространяется под лицензией **MIT**. См. файл [`LICENSE`](LICENSE) для подробностей.