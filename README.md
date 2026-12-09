# Шаг 3
*Написал модуль*
```
#!/usr/bin/python

# Copyright: (c) 2018, Terry Jones <terry.jones@example.org>
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)
from __future__ import (absolute_import, division, print_function)
__metaclass__ = type

DOCUMENTATION = r'''
---
module: my_own_module

short_description: Создаёт текстовый файл с заданным содержимым

version_added: "1.0.0"

description:
    - Этот модуль создаёт текстовый файл по указанному пути с заданным содержимым.
    - Модуль идемпотентен: если файл уже существует с тем же содержимым,
      изменения не вносятся и C(changed) возвращается как C(false).

options:
    path:
        description:
            - Абсолютный путь к файлу, который нужно создать.
            - Родительская директория должна существовать.
        required: true
        type: path
    content:
        description:
            - Содержимое, которое нужно записать в файл.
        required: true
        type: str

author:
    - Your Name (@yourGitHubHandle)
'''

EXAMPLES = r'''
# Создать простой текстовый файл
- name: Создать файл с приветствием
  my_namespace.my_collection.my_own_module:
    path: /tmp/hello.txt
    content: "hello world\n"

# Создать конфигурационный файл с многострочным содержимым
- name: Создать конфигурационный файл
  my_namespace.my_collection.my_own_module:
    path: /etc/myapp/config.conf
    content: |
      key1=value1
      key2=value2

# Идемпотентный вызов — повторный запуск вернёт changed=false
- name: Повторно создать тот же файл
  my_namespace.my_collection.my_own_module:
    path: /tmp/hello.txt
    content: "hello world\n"
'''

RETURN = r'''
path:
    description: Абсолютный путь к созданному файлу.
    type: str
    returned: always
    sample: /tmp/hello.txt
content:
    description: Содержимое, записанное в файл.
    type: str
    returned: always
    sample: 'hello world'
'''

import os

from ansible.module_utils.basic import AnsibleModule


def run_module():
    module_args = dict(
        path=dict(type='path', required=True),
        content=dict(type='str', required=True),
    )

    result = dict(
        changed=False,
        path='',
        content='',
    )

    module = AnsibleModule(
        argument_spec=module_args,
        supports_check_mode=True,
    )

    path = module.params['path']
    content = module.params['content']

    result['path'] = path
    result['content'] = content

    # 1. Валидация: путь должен быть абсолютным
    if not os.path.isabs(path):
        module.fail_json(
            msg="Параметр 'path' должен быть абсолютным путём: %s" % path,
            **result
        )

    # 2. Проверка текущего состояния файла
    file_exists = os.path.exists(path)
    current_content = None

    if file_exists:
        if not os.path.isfile(path):
            module.fail_json(
                msg="Путь существует, но это не обычный файл: %s" % path,
                **result
            )
        try:
            with open(path, 'r') as f:
                current_content = f.read()
        except (IOError, OSError) as e:
            module.fail_json(
                msg="Не удалось прочитать существующий файл %s: %s" % (path, e),
                **result
            )

    # 3. Определение необходимости изменений (идемпотентность)
    needs_change = (not file_exists) or (current_content != content)

    if not needs_change:
        # Файл уже существует с нужным содержимым — ничего не делаем
        module.exit_json(**result)

    result['changed'] = True

    # 4. В check mode не выполняем реальных изменений
    if module.check_mode:
        module.exit_json(**result)

    # 5. Проверка родительской директории перед записью
    parent_dir = os.path.dirname(path)
    if parent_dir and not os.path.isdir(parent_dir):
        module.fail_json(
            msg="Родительская директория не существует: %s" % parent_dir,
            **result
        )

    # 6. Запись файла
    try:
        with open(path, 'w') as f:
            f.write(content)
    except (IOError, OSError) as e:
        module.fail_json(
            msg="Не удалось записать файл %s: %s" % (path, e),
            **result
        )

    module.exit_json(**result)


def main():
    run_module()


if __name__ == '__main__':
    main()
```

# Шаг 4
*Проверил локально передав в модуль json с параметрами запуска*
```
echo '{"ANSIBLE_MODULE_ARGS": {"path": "/tmp/ansible_test.txt", "content": "hello world\n"}}'   | python3 library/my_own_module.py
```
Получил вывод
```
{"changed": true, "path": "/tmp/ansible_test.txt", "content": "hello world\n", "uid": 1000, "gid": 1000, "owner": "user", "group": "user", "mode": "0644", "state": "file", "size": 12}
```
# Шаг 5
*Написал single playbook*
```
---
- name: Test my_test module
  hosts: local
  gather_facts: false

  tasks:
    - name: Создать файл с содержимым
      my_own_module:
        path: /tmp/ansible_playbook_test.txt
        content: |
          hello from playbook
          second line
      register: file_result
```

# Шаг 6
*Проверил плейбук на идемпотентность*
```
root@nb-grishunin:/home/mfc-admin/NETOLOGY/ansible/playbooks# ansible-playbook -i hosts.yaml playbook.yaml 

PLAY [Test my_test module] ********************************************************************************************************

TASK [Создать файл с содержимым] **************************************************************************************************
changed: [localhost]

PLAY RECAP ************************************************************************************************************************
localhost                  : ok=1    changed=1    unreachable=0    failed=0    skipped=0    rescued=0    ignored=0   

root@nb-grishunin:/home/mfc-admin/NETOLOGY/ansible/playbooks# ansible-playbook -i hosts.yaml playbook.yaml 

PLAY [Test my_test module] ********************************************************************************************************

TASK [Создать файл с содержимым] **************************************************************************************************
ok: [localhost]

PLAY RECAP ************************************************************************************************************************
localhost                  : ok=1    changed=0    unreachable=0    failed=0    skipped=0    rescued=0    ignored=0   
```

# Шаг 7
*Вышел из venv командой:*
```deactivate```

# Шаг 8
*Инициализировал новую коллецию командой:*
```ansible-galaxy collection init my_own_namespace.yandex_cloud_elk```

# Шаг 9
*Перенёс модуль в коллецию в директорию plugins/modules в коллекции*

# Шаг 10
*Создал необходимую роль(см исходники репо)*

# Шаг 11
*Создал плейбук для использования роли из коллекции*
```
---
- name: Test my_test playbook
  hosts: local
  gather_facts: false

  tasks:
    - name: Import a collection role
      ansible.builtin.import_role:
        name: my_own_namespace.yandex_cloud_elk.my_test_role
```
Структура каталогов сейчас имеет следующий вид:
```
.
├── collections
│   └── ansible_collections
│       └── my_own_namespace
│           └── yandex_cloud_elk
│               ├── docs
│               ├── galaxy.yml
│               ├── meta
│               │   └── runtime.yml
│               ├── plugins
│               │   ├── modules
│               │   │   └── my_own_module.py
│               │   └── README.md
│               ├── README.md
│               └── roles
│                   └── my_test_role
│                       ├── defaults
│                       │   └── main.yml
│                       ├── files
│                       ├── handlers
│                       │   └── main.yml
│                       ├── meta
│                       │   └── main.yml
│                       ├── README.md
│                       ├── tasks
│                       │   └── main.yml
│                       ├── templates
│                       ├── tests
│                       │   ├── inventory
│                       │   └── test.yml
│                       └── vars
│                           └── main.yml
├── hosts.yaml
├── playbook.yaml
└── README.md
```

# Шаг 12
*Заполнил документацию по коллекции и выложил в репо с тегом 1.0.0*

# Шаг 13
*Создал архив коллекции, находясь в корневой дирректории коллекции ./collections/ansible_collections/my_own_namespace/yandex_cloud_elk*
```
ansible-galaxy collection build
```

# Шаг 14-16
*Создал директорию step_14 и перенёс туда playbook.yaml hosts.yaml и my_own_namespace-yandex_cloud_elk.tar.gz и выполнил команду установки коллекции*
```ansible-galaxy collection install my_own_namespace-yandex_cloud_elk-1.0.0.tar.gz```
После этого запустил плейбук
```
ansible-playbook -i hosts.yaml playbook.yaml
```
Получил вывод
```
PLAY [Test my_test playbook] ******************************************************************************************************

TASK [my_own_namespace.yandex_cloud_elk.my_test_role : Create file with content using my_test module] *****************************
[WARNING]: Platform linux on host localhost is using the discovered Python interpreter at /usr/bin/python3.11, but future
installation of another Python interpreter could change the meaning of that path. See https://docs.ansible.com/ansible-
core/2.18/reference_appendices/interpreter_discovery.html for more information.
ok: [localhost]

PLAY RECAP ************************************************************************************************************************
localhost                  : ok=1    changed=0    unreachable=0    failed=0    skipped=0    rescued=0    ignored=0
```

# Шаг 17
*Вместо скринов предоставил вывод выполненных команд в необходимых шагах*