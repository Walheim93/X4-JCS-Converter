"""Session-only localization for the converter."""
import re
current='en'
options={'en':'English','de':'Deutsch','fr':'Français','es':'Español','ru':'Русский','zh':'简体中文'}
x4_codes={'en':'044','de':'049','fr':'033','es':'034','ru':'007','zh':'086'}
labels={
'Alle auswählen':'Select all','Alle abwählen':'Deselect all','Ordner wählen …':'Choose folder …',
'Aktualisieren':'Refresh','Schiffe und Zubehör':'Ships and equipment','Auswahl prüfen':'Check selection',
'Patch erstellen und installieren':'Create and install patch','Protokoll speichern':'Save log',
'Abbrechen':'Cancel','Überschreiben':'Overwrite','Konvertierung':'Conversion','Bitte warte bis zum Abschluss.':'Please wait until the operation finishes.',
'Protokoll':'Log','Lesefehler':'Read error','Installation angehalten':'Installation paused',
'Bitte „Ordner wählen“ anklicken und extensions auswählen.':'Click “Choose folder” and select extensions.',
'Mods auswählen.':'Select mods.','Lese Schiffsdaten …':'Reading ship data …',
'Testet die Konvertierung ohne Installation.\nDie Originaldateien bleiben unverändert.':'Tests conversion without installing a patch.\nOriginal files remain unchanged.',
'Patch installieren':'Install patch','Jede Mod erhält einen eigenen Patch-Ordner':'Each mod gets its own patch folder',
'Der Patch wird in diesem Ordner installiert':'The patch will be installed in this folder',
'Schließe X4 vor der Installation.':'Close X4 before installing.',
'Bereits installierte Patches ersetzen?':'Replace existing patches?',
'Installation abgebrochen. Vorhandene Patches bleiben unverändert.':'Installation cancelled. Existing patches remain unchanged.',
'Konvertiere Auswahl …':'Converting selection …',
}
phrases={
'Die neuen Patches ersetzen die bisherige Auswahl. Die Original-Mods bleiben unverändert.':'The new patches replace the previous selection. Original mods remain unchanged.',
'Alte Patch-Ordner werden durch einzelne Ordner je Mod ersetzt.':'Old patch folders will be replaced with one folder per mod.',
'Kollisionsdateien ausgewählt.':'collision files selected.',
'Mod oder Archiv nicht lesbar':'Cannot read mod or archive',
'XML zu groß für Namenssuche:':'XML too large for name lookup:',
'Namenssuche überspringt ':'Name lookup skipped ',
'JCS-Datei(en) gefunden. „Auswahl prüfen“ testet das Format.':'JCS file(s) found. Use “Check selection” to test the format.',
'Keine Schiffsdefinitionen oder JCS-Dateien erkannt.':'No ship definitions or JCS files found.',
'Schiffsdefinitionen:':'Ship definitions:',
'Keine eigenen JCS-Dateien zum Konvertieren.':'No custom JCS files to convert.',
'Keine eigenen JCS-Dateien. Details stehen im Protokoll.':'No custom JCS files. See the log for details.',
' · Hauptspiel':' · Base game',' · Modellquelle unklar':' · Unknown model source',' · ohne eigene JCS':' · no custom JCS',
'Zubehör / Sonstiges · ':'Equipment / Other · ',
'Ordner bleibt geschützt. Kein eindeutig zugehöriger Converter-Patch':'Folder protected. Could not confirm a matching converter patch',
'Alter und neuer Patch sind gleichzeitig vorhanden. Bitte die Ordner prüfen.':'Both old and new patches exist. Check the folders.',
'enthält weitere Mods. Zum Aufteilen alle zugehörigen Mods mit JCS-Dateien auswählen oder den Sammelpatch separat sichern und entfernen.':'includes other mods. Select all related mods with JCS files or back up and remove the combined patch.',
'Sammelpatch bitte prüfen':'Check combined patch','Zielordner hat sich geändert.':'Target folder changed.',
'Sicherung konnte nicht vollständig entfernt werden':'Could not fully remove backup',
'Dateiliste geändert. Bitte F5 drücken und erneut prüfen.':'File list changed. Press F5 and check again.',
'Vorhandene Patches vor dem Ersetzen bestätigen.':'Confirm replacement of existing patches.',
'Patch-ID stimmt mit der Original-ID überein.':'Patch ID matches original ID.',
'Ziele haben sich geändert. Bitte erneut prüfen.':'Targets changed. Check again.',
'Schiffsgruppen:':'Ship groups:','Zubehör:':'Equipment:','Dateien:':'Files:','Abgewählt:':'Deselected:',
' installiert. Aktivierung im X4-Erweiterungsmenü prüfen.':' installed. Check activation in the X4 Extensions menu.',
'Prüfung erfolgreich. Du kannst jetzt den Patch erstellen und installieren.':'Check passed. You can now create and install the patch.',
'Ziele:':'Targets:','Probelauf abgeschlossen. Erst der Installationsbutton legt den Patch an.':'Test complete. Only the install button creates a patch.',
'Installation fehlgeschlagen.':'Installation failed.','Prüfung fehlgeschlagen.':'Check failed.',
'Betroffen:':'Affected:','Dateien prüfen oder betroffene Gruppen abwählen und erneut testen.':'Check files or deselect affected groups and try again.',
'Kein neuer Patch installiert.':'No new patch installed.','─── Ergebnis ───':'─── Result ───','Erfolgreich:':'Successful:',
'Dateifehler:':'File errors:','Ungeprüft:':'Unchecked:','Originaldateien unverändert.':'Original files unchanged.'
}

translations={
    'Alle auswählen': ('Tout sélectionner', 'Seleccionar todo', 'Выбрать всё', '全选'),
    'Alle abwählen': ('Tout désélectionner', 'Deseleccionar todo', 'Снять выделение', '取消全选'),
    'Ordner wählen …': ('Choisir un dossier…', 'Elegir carpeta…', 'Выбрать папку…', '选择文件夹…'),
    'Aktualisieren': ('Actualiser', 'Actualizar', 'Обновить', '刷新'),
    'Schiffe und Zubehör': ('Vaisseaux et équipement', 'Naves y equipo', 'Корабли и оборудование', '飞船与装备'),
    'Auswahl prüfen': ('Vérifier la sélection', 'Comprobar selección', 'Проверить выбор', '检查所选项'),
    'Patch erstellen und installieren': ('Créer et installer le correctif', 'Crear e instalar parche', 'Создать и установить патч', '创建并安装补丁'),
    'Protokoll speichern': ('Enregistrer le journal', 'Guardar registro', 'Сохранить журнал', '保存日志'),
    'Abbrechen': ('Annuler', 'Cancelar', 'Отмена', '取消'),
    'Überschreiben': ('Remplacer', 'Sobrescribir', 'Заменить', '覆盖'),
    'Konvertierung': ('Conversion', 'Conversión', 'Преобразование', '转换'),
    'Bitte warte bis zum Abschluss.': ('Veuillez patienter jusqu’à la fin de l’opération.', 'Espera a que termine el proceso.', 'Дождитесь завершения операции.', '请等待操作完成。'),
    'Protokoll': ('Journal', 'Registro', 'Журнал', '日志'),
    'Lesefehler': ('Erreur de lecture', 'Error de lectura', 'Ошибка чтения', '读取错误'),
    'Installation angehalten': ('Installation en pause', 'Instalación en pausa', 'Установка приостановлена', '安装已暂停'),
    'Bitte „Ordner wählen“ anklicken und extensions auswählen.': ('Cliquez sur « Choisir un dossier » et sélectionnez extensions.', 'Pulsa «Elegir carpeta» y selecciona extensions.', 'Нажмите «Выбрать папку» и укажите папку extensions.', '点击“选择文件夹”，然后选择 extensions 文件夹。'),
    'Mods auswählen.': ('Sélectionnez des mods.', 'Selecciona los mods.', 'Выберите моды.', '请选择模组。'),
    'Lese Schiffsdaten …': ('Lecture des données des vaisseaux…', 'Leyendo datos de las naves…', 'Чтение данных кораблей…', '正在读取飞船数据…'),
    'Testet die Konvertierung ohne Installation.\nDie Originaldateien bleiben unverändert.': ('Teste la conversion sans installer de correctif.\nLes fichiers originaux restent intacts.', 'Prueba la conversión sin instalar el parche.\nLos originales quedan intactos.', 'Проверка без установки патча.\nИсходные файлы не изменяются.', '测试转换，不安装补丁。\n原始文件保持不变。'),
    'Patch installieren': ('Installer le correctif', 'Instalar parche', 'Установить патч', '安装补丁'),
    'Jede Mod erhält einen eigenen Patch-Ordner': ('Chaque mod aura son propre dossier de correctif', 'Cada mod tendrá su propia carpeta de parche', 'Для каждого мода будет создана отдельная папка патча', '每个模组的补丁将放入独立文件夹'),
    'Der Patch wird in diesem Ordner installiert': ('Dossier d’installation du correctif', 'El parche se instalará en esta carpeta', 'Патч будет установлен в эту папку', '补丁将安装到此文件夹'),
    'Schließe X4 vor der Installation.': ('Fermez X4 avant l’installation.', 'Cierra X4 antes de instalar.', 'Закройте X4 перед установкой.', '安装前请关闭 X4。'),
    'Bereits installierte Patches ersetzen?': ('Remplacer les correctifs existants ?', '¿Sobrescribir los parches existentes?', 'Заменить установленные патчи?', '覆盖现有补丁？'),
    'Installation abgebrochen. Vorhandene Patches bleiben unverändert.': ('Installation annulée. Les correctifs existants restent intacts.', 'Instalación cancelada. Los parches existentes se conservan.', 'Установка отменена. Существующие патчи не изменены.', '安装已取消。现有补丁保持不变。'),
    'Konvertiere Auswahl …': ('Conversion en cours…', 'Convirtiendo la selección…', 'Преобразование выбранных файлов…', '正在转换所选文件…'),
    'Die neuen Patches ersetzen die bisherige Auswahl. Die Original-Mods bleiben unverändert.': ('Les nouveaux correctifs remplacent la sélection précédente. Les mods originaux restent intacts.', 'Los nuevos parches sustituyen la selección anterior. Los mods originales no cambian.', 'Новые патчи заменят предыдущий набор. Исходные моды не изменятся.', '新补丁将替换之前的选择。原始模组保持不变。'),
    'Alte Patch-Ordner werden durch einzelne Ordner je Mod ersetzt.': ('Les anciens dossiers seront remplacés par un dossier par mod.', 'Las carpetas antiguas se sustituirán por una carpeta por mod.', 'Вместо старых папок патчей будет создана отдельная папка для каждого мода.', '旧补丁文件夹将替换为每个模组单独的文件夹。'),
    'Kollisionsdateien ausgewählt.': ('fichier(s) de collision sélectionné(s).', 'archivo(s) de colisión seleccionado(s).', 'файл(ов) коллизий выбрано.', '个碰撞文件已选中。'),
    'Mod oder Archiv nicht lesbar': ('Lecture du mod ou de l’archive impossible', 'No se puede leer el mod o el archivo', 'Не удалось прочитать мод или архив', '无法读取模组或压缩包'),
    'XML zu groß für Namenssuche:': ('XML trop volumineux pour la recherche de noms :', 'XML demasiado grande para buscar nombres:', 'XML слишком велик для поиска имён:', 'XML 过大，无法查找名称：'),
    'Namenssuche überspringt ': ('Recherche de noms ignorée pour ', 'Búsqueda de nombres omitida para ', 'Пропущен поиск имён в ', '已跳过名称查找 '),
    'JCS-Datei(en) gefunden. „Auswahl prüfen“ testet das Format.': ('fichier(s) JCS trouvé(s). Cliquez sur « Vérifier la sélection » pour tester le format.', 'archivo(s) JCS encontrado(s). Usa «Comprobar selección» para verificar el formato.', 'файл(ов) JCS найдено. Нажмите «Проверить выбор» для проверки формата.', '个 JCS 文件。点击“检查所选项”验证格式。'),
    'Keine Schiffsdefinitionen oder JCS-Dateien erkannt.': ('Aucune définition de vaisseau ni aucun fichier JCS détecté.', 'No se encontraron definiciones de naves ni archivos JCS.', 'Определения кораблей и файлы JCS не найдены.', '未找到飞船定义或 JCS 文件。'),
    'Schiffsdefinitionen:': ('Définitions de vaisseaux :', 'Definiciones de naves:', 'Определения кораблей:', '飞船定义：'),
    'Keine eigenen JCS-Dateien zum Konvertieren.': ('Aucun fichier JCS propre au mod à convertir.', 'No hay archivos JCS propios que convertir.', 'Нет собственных файлов JCS для преобразования.', '没有可转换的模组自带 JCS 文件。'),
    'Keine eigenen JCS-Dateien. Details stehen im Protokoll.': ('Aucun fichier JCS propre au mod. Consultez le journal.', 'No hay archivos JCS propios. Consulta el registro.', 'Нет собственных файлов JCS. См. журнал.', '模组没有自带 JCS 文件。详见日志。'),
    ' · Hauptspiel': (' · Jeu de base', ' · Juego base', ' · Базовая игра', ' · 基础游戏'),
    ' · Modellquelle unklar': (' · Origine du modèle inconnue', ' · Origen del modelo desconocido', ' · Источник модели неизвестен', ' · 模型来源未知'),
    ' · ohne eigene JCS': (' · sans JCS propre', ' · sin JCS propios', ' · без собственных JCS', ' · 无自带 JCS'),
    'Zubehör / Sonstiges · ': ('Équipement / Autres · ', 'Equipo / Otros · ', 'Оборудование / Прочее · ', '装备 / 其他 · '),
    'Ordner bleibt geschützt. Kein eindeutig zugehöriger Converter-Patch': ('Dossier protégé. Impossible de confirmer l’origine du correctif', 'Carpeta protegida. No se pudo confirmar el parche correspondiente', 'Папка защищена. Не удалось подтвердить соответствие патча', '文件夹受保护。无法确认补丁是否匹配'),
    'Alter und neuer Patch sind gleichzeitig vorhanden. Bitte die Ordner prüfen.': ('Les deux versions du correctif sont présentes. Vérifiez les dossiers.', 'Existen el parche antiguo y el nuevo. Comprueba las carpetas.', 'Обнаружены старый и новый патчи. Проверьте папки.', '新旧补丁同时存在。请检查文件夹。'),
    'enthält weitere Mods. Zum Aufteilen alle zugehörigen Mods mit JCS-Dateien auswählen oder den Sammelpatch separat sichern und entfernen.': ('inclut d’autres mods. Sélectionnez tous les mods associés avec fichiers JCS ou sauvegardez et retirez le correctif commun.', 'incluye otros mods. Selecciona todos los mods relacionados con archivos JCS o guarda una copia del parche conjunto y retíralo.', 'включает другие моды. Выберите все связанные моды с JCS или сохраните резервную копию общего патча и удалите его.', '包含其他模组。请选择所有带 JCS 文件的相关模组，或备份并移除合并补丁。'),
    'Sammelpatch bitte prüfen': ('Vérifiez le correctif commun', 'Comprueba el parche conjunto', 'Проверьте общий патч', '请检查合并补丁'),
    'Zielordner hat sich geändert.': ('Le dossier cible a changé.', 'La carpeta de destino ha cambiado.', 'Папка назначения изменилась.', '目标文件夹已更改。'),
    'Sicherung konnte nicht vollständig entfernt werden': ('Suppression incomplète de la sauvegarde', 'No se pudo eliminar toda la copia de seguridad', 'Не удалось полностью удалить резервную копию', '未能完全删除备份'),
    'Dateiliste geändert. Bitte F5 drücken und erneut prüfen.': ('La liste a changé. Appuyez sur F5 et vérifiez à nouveau.', 'La lista ha cambiado. Pulsa F5 y vuelve a comprobarla.', 'Список файлов изменился. Нажмите F5 и повторите проверку.', '文件列表已更改。请按 F5 后重新检查。'),
    'Vorhandene Patches vor dem Ersetzen bestätigen.': ('Confirmez le remplacement des correctifs existants.', 'Confirma la sustitución de los parches existentes.', 'Подтвердите замену существующих патчей.', '请确认覆盖现有补丁。'),
    'Patch-ID stimmt mit der Original-ID überein.': ('L’identifiant du correctif est identique à celui du mod.', 'El ID del parche coincide con el original.', 'Идентификаторы патча и мода совпадают.', '补丁 ID 与原始模组相同。'),
    'Ziele haben sich geändert. Bitte erneut prüfen.': ('Les destinations ont changé. Vérifiez à nouveau.', 'Los destinos han cambiado. Vuelve a comprobarlos.', 'Целевые папки изменились. Повторите проверку.', '目标已更改。请重新检查。'),
    'Schiffsgruppen:': ('Groupes de vaisseaux :', 'Grupos de naves:', 'Группы кораблей:', '飞船组：'),
    'Zubehör:': ('Équipement :', 'Equipo:', 'Оборудование:', '装备：'),
    'Dateien:': ('Fichiers :', 'Archivos:', 'Файлы:', '文件：'),
    'Abgewählt:': ('Désélectionnés :', 'Deseleccionados:', 'Исключено:', '已取消选择：'),
    ' installiert. Aktivierung im X4-Erweiterungsmenü prüfen.': (' installés. Vérifiez leur activation dans le menu Extensions de X4.', ' instalados. Comprueba su activación en el menú de extensiones de X4.', ' установлено. Проверьте активацию в меню расширений X4.', ' 已安装。请在 X4 扩展菜单中确认已启用。'),
    'Prüfung erfolgreich. Du kannst jetzt den Patch erstellen und installieren.': ('Vérification réussie. Vous pouvez créer et installer le correctif.', 'Comprobación correcta. Ya puedes crear e instalar el parche.', 'Проверка пройдена. Можно создать и установить патч.', '检查通过。现在可以创建并安装补丁。'),
    'Ziele:': ('Destinations :', 'Destinos:', 'Назначения:', '目标：'),
    'Probelauf abgeschlossen. Erst der Installationsbutton legt den Patch an.': ('Test terminé. Seul le bouton d’installation crée un correctif.', 'Prueba terminada. Solo el botón de instalación crea el parche.', 'Проверка завершена. Патч создаётся только при установке.', '测试完成。只有点击安装按钮才会创建补丁。'),
    'Installation fehlgeschlagen.': ('Échec de l’installation.', 'Error de instalación.', 'Ошибка установки.', '安装失败。'),
    'Prüfung fehlgeschlagen.': ('Échec de la vérification.', 'Error de comprobación.', 'Ошибка проверки.', '检查失败。'),
    'Betroffen:': ('Éléments concernés :', 'Elementos afectados:', 'Затронуто:', '受影响项目：'),
    'Dateien prüfen oder betroffene Gruppen abwählen und erneut testen.': ('Vérifiez les fichiers ou désélectionnez les groupes concernés et réessayez.', 'Comprueba los archivos o desmarca los grupos afectados y vuelve a intentarlo.', 'Проверьте файлы или снимите отметки с проблемных групп и повторите проверку.', '检查文件或取消选择受影响的组，然后重试。'),
    'Kein neuer Patch installiert.': ('Aucun nouveau correctif installé.', 'No se instaló ningún parche nuevo.', 'Новые патчи не установлены.', '未安装新补丁。'),
    '─── Ergebnis ───': ('─── Résultat ───', '─── Resultado ───', '─── Результат ───', '─── 结果 ───'),
    'Erfolgreich:': ('Réussis :', 'Correctos:', 'Успешно:', '成功：'),
    'Dateifehler:': ('Erreurs de fichier :', 'Errores de archivo:', 'Ошибки файлов:', '文件错误：'),
    'Ungeprüft:': ('Non vérifiés :', 'Sin comprobar:', 'Не проверено:', '未检查：'),
    'Originaldateien unverändert.': ('Fichiers originaux inchangés.', 'Archivos originales sin cambios.', 'Исходные файлы не изменены.', '原始文件保持不变。'),
}
translations.update({
    'Mods':('Mods','Mods','Моды','模组'),
    ' · Size ':(' · Taille ',' · Tamaño ',' · Размер ',' · 尺寸 '),
    'Unsupported files. No installation. Review SKIP entries.':('Fichiers incompatibles. Installation annulée. Consultez les lignes SKIP.','Archivos incompatibles. Instalación cancelada. Revisa las líneas SKIP.','Несовместимые файлы. Установка отменена. См. строки SKIP.','文件不兼容。安装已取消，请查看 SKIP 记录。'),
    ' converted':(' convertis',' convertidos',' преобразовано',' 已转换'),
})
extra=('fr','es','ru','zh')
phrases.update({
    'Installation abgeschlossen':'Installation complete',
    'Bitte Originalmod und Patch im X4-Erweiterungsmenü aktivieren.':'Enable the original mod and its patch in the X4 Extensions menu.'
})
translations.update({
    'Installation abgeschlossen':('Installation terminée','Instalación completada','Установка завершена','安装完成'),
    'Bitte Originalmod und Patch im X4-Erweiterungsmenü aktivieren.':(
        'Activez le mod original et son correctif dans le menu Extensions de X4.',
        'Activa el mod original y su parche en el menú de extensiones de X4.',
        'Включите исходный мод и патч в меню расширений X4.',
        '请在 X4 扩展菜单中启用原始模组和补丁。')
})
pattern=re.compile('|'.join(map(re.escape,[*phrases,'Mods:', ' · Size ','Unsupported files. No installation. Review SKIP entries.',' converted'])))
install_titles=('Installer les correctifs ({})','Instalar parches ({})','Установить патчи ({})','安装 {} 个补丁')
installed=('Correctifs installés : {}. Vérifiez leur activation dans le menu Extensions de X4.',
           'Parches instalados: {}. Comprueba su activación en el menú de extensiones de X4.',
           'Установлено патчей: {}. Проверьте активацию в меню расширений X4.',
           '已安装 {} 个补丁。请在 X4 扩展菜单中确认已启用。')

def tr(text):
    if current=='de': return text
    if current=='en':
        if text in labels: return labels[text]
        if re.fullmatch(r'\d+ Patches installieren',text): return 'Install '+text.split()[0]+' patches'
        return pattern.sub(lambda m:phrases.get(m[0],m[0]),text)
    idx=extra.index(current)
    if text in translations: return translations[text][idx]
    if re.fullmatch(r'\d+ Patches installieren',text):
        return install_titles[idx].format(text.split()[0])
    match=re.fullmatch(r'(OK )?(\d+) Patch(?:es)? installiert\. Aktivierung im X4-Erweiterungsmenü prüfen\.',text)
    if match:
        return (match[1] or '')+installed[idx].format(match[2])
    def sub(m):
        return translations['Mods'][idx]+':' if m[0]=='Mods:' else translations[m[0]][idx]
    return pattern.sub(sub,text)

# Optional BSGM correction
for key, english, *others in [
('Fehlerkorrektur','Bug fixes','Correctifs','Correcciones','Исправления','错误修复'),
('Korrektur installieren','Install fix','Installer le correctif','Instalar corrección','Установить исправление','安装修复'),
('Zuerst den normalen Patch für die RoR-Hauptmod installieren.','Install the standard patch for the main RoR mod first.','Installez d’abord le patch normal du mod principal RoR.','Primero instala el parche normal del mod principal RoR.','Сначала установите обычный патч для основной модификации RoR.','请先为 RoR 主模组安装常规补丁。'),
('Bitte zuerst den normalen Patch neu installieren.','Please reinstall the standard patch first.','Réinstallez d’abord le patch normal.','Primero reinstala el parche normal.','Сначала переустановите обычный патч.','请先重新安装常规补丁。'),
('Nur wenn du dich nach dem Aufstehen mit ausgerüsteter BSGM nicht bewegen oder umsehen kannst.','Use only if you cannot move or look around after standing up with BSGM equipped.','Si vous ne pouvez plus bouger ou regarder autour de vous après vous être levé avec la BSGM équipée.','Solo si no puedes moverte o mirar alrededor al levantarte con la BSGM equipada.','Если после подъёма с кресла с установленной BSGM нельзя двигаться или осматриваться.','仅当装备 BSGM 后起身无法移动或环顾时使用。'),
('Wenn X4 mit RoR VRO und VRO beim Start im Ladebildschirm hängen bleibt. Die Schiffsbalance kann von der ursprünglichen Mod abweichen.', 'If X4 gets stuck on the loading screen at startup with RoR VRO and VRO. Ship balance may differ from the original mod.', 'Si X4 reste bloqué au chargement avec RoR VRO et VRO. L’équilibrage des vaisseaux peut différer de celui du mod d’origine.', 'Si X4 se queda cargando al iniciar con RoR VRO y VRO. El equilibrio de las naves puede ser distinto al del mod original.', 'Если X4 зависает при загрузке с RoR VRO и VRO. Баланс кораблей может отличаться от оригинального мода.', '当同时启用 RoR VRO 和 VRO 后 X4 启动时卡在加载界面。舰船平衡性可能与原模组有所不同。'),
('Nach erfolgreicher Prüfung wird der Ordner ror_vro endgültig gelöscht.', 'After verification, the ror_vro folder will be permanently deleted.', 'Après vérification, le dossier ror_vro sera définitivement supprimé.', 'Tras la verificación se eliminará definitivamente la carpeta ror_vro.', 'После успешной проверки папка ror_vro будет удалена безвозвратно.', '验证成功后将永久删除 ror_vro 文件夹。'),
('ror_vro gelöscht.', 'ror_vro deleted.', 'ror_vro supprimé.', 'ror_vro eliminado.', 'Папка ror_vro удалена.', '已删除 ror_vro。'),
('Ordner bereits vorhanden. Keine Änderung.','Folder already exists. No changes made.','Dossier déjà présent. Aucune modification.','La carpeta ya existe. Sin cambios.','Папка уже существует. Изменений нет.','文件夹已存在，未做更改。'),
('Korrektur installiert. Bitte im X4-Erweiterungsmenü aktivieren.','Fix installed. Enable it in the X4 Extensions menu.','Correctif installé. Activez-le dans les extensions de X4.','Corrección instalada. Actívala en las extensiones de X4.','Исправление установлено. Включите его в меню расширений X4.','修复已安装。请在 X4 扩展菜单中启用。'),
('Waffenänderungen gefunden. Normale Patches neu erstellen und überschreiben.','Weapon changes found. Rebuild and overwrite standard patches.','Armes modifiées. Recréez et remplacez les patchs normaux.','Armas modificadas. Vuelve a crear y sobrescribir los parches normales.','Обнаружены изменения оружия. Пересоздайте обычные патчи с заменой.','检测到武器修改。请重新生成并覆盖常规补丁。')
]:
    labels[key] = english
    translations[key] = tuple(others)
