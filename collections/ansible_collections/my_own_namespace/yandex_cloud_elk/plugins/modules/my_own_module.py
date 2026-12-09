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
  my_namespace.my_collection.my_test:
    path: /tmp/hello.txt
    content: "hello world\n"

# Создать конфигурационный файл с многострочным содержимым
- name: Создать конфигурационный файл
  my_namespace.my_collection.my_test:
    path: /etc/myapp/config.conf
    content: |
      key1=value1
      key2=value2

# Идемпотентный вызов — повторный запуск вернёт changed=false
- name: Повторно создать тот же файл
  my_namespace.my_collection.my_test:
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