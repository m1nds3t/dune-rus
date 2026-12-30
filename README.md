<p align="center">
  <a href="https://steamcommunity.com/sharedfiles/filedetails/?id=3858548795"><img src="docs/workshop/arrakis.png" width="100%" alt="Дюна. Известная Вселенная — русификатор Dune — The Known Universe для Crusader Kings III"></a>
</p>

<p align="center">
  <strong>Русификатор 0.6.3</strong> · Dune 0.24.010 · CK3 1.21.*
</p>

<p align="center">
  <a href="https://steamcommunity.com/sharedfiles/filedetails/?id=3858548795"><img src="docs/workshop/steam.png" width="49%" alt="Русификатор в Steam"></a>
  <a href="https://steamcommunity.com/sharedfiles/filedetails/?id=3803513625"><img src="docs/workshop/original.png" width="49%" alt="Оригинальный мод в Steam"></a>
</p>

Перевёл все **51 763 строки** Dune — The Known Universe, от выбора Великого дома до Книги учёта воды в сиетче. Переводом занимаюсь один, вычитку продолжаю.

<a name="установка"></a>
<img src="docs/workshop/install.png" width="100%" alt="Порядок загрузки">

Подпишитесь на оба мода в Steam и включите их в одном игровом наборе. В лаунчере поставьте **русификатор ниже оригинала**. Выберите русский язык и перезапустите CK3.

<p align="center"><img src="docs/workshop/order.png" width="100%" alt="1. Dune - The Known Universe (Public Beta). 2. Dune - The Known Universe | Русификатор."></p>

<details>
<summary><strong>Установка вручную через GitHub</strong></summary>

1. Подпишитесь на [оригинальный мод](https://steamcommunity.com/sharedfiles/filedetails/?id=3803513625) и [скачайте ZIP с переводом](https://github.com/m1nds3t/dune-rus/archive/refs/heads/main.zip).
2. Распакуйте архив в `Документы/Paradox Interactive/Crusader Kings III/mod`. Назовите папку перевода `dune-rus`. Внутри должны лежать `descriptor.mod` и папка `localization`.
3. Скопируйте `descriptor.mod` на уровень выше, в `mod`, под именем `dune_rus_local.mod`. В конец копии добавьте строку `path="mod/dune-rus"`.
4. В папке `dune-rus` выполните команду ниже. Нужен Python 3.10 или новее. Если библиотека Steam находится в другом месте, укажите свой путь к оригиналу.

   ```powershell
   python -m tools.prepare_local "C:\SteamLibrary\steamapps\workshop\content\1158310\3803513625"
   ```

5. В лаунчере включите «Dune - The Known Universe | Русский перевод (local)» после оригинала. Выберите русский язык и перезапустите CK3.

Команда читает файлы оригинала 0.24.010 и создаёт в папке перевода `common`, `history` и `gui`. Это нужно для пяти фамилий, пяти имён, подробных подсказок в требованиях и названий конфессий в окне инвеституры. При обновлении распакуйте архив в новую папку. В версии из Steam всё уже подготовлено.

</details>

<a name="что-нового-в-062"></a>
<a name="что-нового-в-063"></a>
<img src="docs/workshop/changes.png" width="100%" alt="Что нового">

**[Версия 0.6.3](https://github.com/m1nds3t/dune-rus/pull/101)** · Исправил 378 строк и добавил 6 недостающих подписей и описаний.

- Уточнил, когда в Ландсрааде достаточно простого большинства, а когда нужно две трети голосов.
- Поправил условия прошений о феоде и передачи места в правлении КООАМ после порицания.
- Вычитал хроники домов и 35 описаний наследий династий.

[Все изменения с первой беты](docs/updates.md)

<a name="как-выглядит-перевод"></a>
<img src="docs/workshop/gallery.png" width="100%" alt="Скриншоты">

<p align="center">
  <a href="docs/sisterhood.png"><img src="docs/sisterhood.png" width="49%" alt="Селекционный реестр Бене Гессерит"></a>
  <a href="docs/voices.png"><img src="docs/voices.png" width="49%" alt="Событие «Голоса внутри»"></a>
</p>

<details>
<summary><strong>Ещё 7 снимков</strong> из игры</summary>

Снимки сделаны в разных версиях мода. Нажмите на картинку, чтобы открыть её целиком.

| Стартовый экран | Главное меню |
|:---:|:---:|
| [![Стартовый экран](docs/start-ru.png)](docs/start-ru.png) | [![Главное меню](docs/menu-ru.png)](docs/menu-ru.png) |
| **Правила игры** | **Сводка по стройкам** |
| [![Правила игры](docs/rules.png)](docs/rules.png) | [![Сводка по стройкам](docs/construction.png)](docs/construction.png) |
| **Арракис** | **Гьеди Прайм** |
| [![Арракис](docs/arrakis.jpg)](docs/arrakis.jpg) | [![Гьеди Прайм](docs/giedi_prime.jpg)](docs/giedi_prime.jpg) |

Иллюстрации загрузочных экранов — Kit.

[Выбор Великого дома в предыдущей версии](docs/great-houses.png)

</details>

<a name="ошибки-перевода"></a>
<img src="docs/workshop/feedback.png" width="100%" alt="Нашли ошибку?">

Если встретите английское имя, обрезанную подсказку или странную фразу, скиньте мне скрин в Discord (**m1ndset**) или [создайте задачу на GitHub](https://github.com/m1nds3t/dune-rus/issues/new). Напишите, за кого играли и где это увидели.
