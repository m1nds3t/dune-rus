<p align="center">
  <a href="https://steamcommunity.com/sharedfiles/filedetails/?id=3858548795"><img src="docs/workshop/arrakis.png" width="100%" alt="Дюна. Известная Вселенная — русификатор Dune — The Known Universe для Crusader Kings III"></a>
</p>

<p align="center">
  <strong>Русификатор 0.7.0</strong> · Dune 0.24.163 · CK3 1.21.*
</p>

<p align="center">
  <a href="https://steamcommunity.com/sharedfiles/filedetails/?id=3858548795"><img src="docs/workshop/steam.png" width="49%" alt="Русификатор в Steam"></a>
  <a href="https://steamcommunity.com/sharedfiles/filedetails/?id=3803513625"><img src="docs/workshop/original.png" width="49%" alt="Оригинальный мод в Steam"></a>
</p>

Перевёл все **56 168 строк** Dune — The Known Universe, от выбора Великого дома до Книги учёта воды в сиетче. Переводом занимаюсь один, вычитку продолжаю.

> **Начните новую игру.** В Dune 0.24.163 сезонная добыча меланжа заменила караваны с пряностью. В старых сохранениях она не запускается.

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

Команда читает файлы оригинала 0.24.163 и создаёт в папке перевода `common`, `history` и `gui`. Это нужно для имён, фамилий, подробных подсказок в требованиях и названий конфессий в окне инвеституры. При обновлении распакуйте архив в новую папку. В версии из Steam всё уже подготовлено.

</details>

<a name="что-нового-в-062"></a>
<a name="что-нового-в-063"></a>
<a name="что-нового-в-070"></a>
<img src="docs/workshop/changes.png" width="100%" alt="Что нового">

**[Версия 0.7.0](https://github.com/m1nds3t/dune-rus/pull/102)** · Добавил 4 979 строк перевода и обновил ещё 2 401.

- Перевёл дуэли канли и тахадди, сезонную добычу меланжа и селекционную программу Бене Гессерит.
- Добавил перевод окна «Оценка угроз», событий профессиональных школ и настольной игры «Хеопс».
- Уточнил подсказки к голосованиям Ландсраада, передаче мест в правлении КООАМ и состязаниям за феоды.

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
