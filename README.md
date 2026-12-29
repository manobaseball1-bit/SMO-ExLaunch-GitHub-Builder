# SMO-ExLaunch-GitHub-Builder
Compile Super Mario Odyssey ExLaunch mods in the cloud for Switch &amp; Emulators (No PC setup required) | Compilez vos mods SMO en ligne sans rien installer sur votre PC.

## Fichiers YAML

Placez les fichiers source `.yaml` ou `.yml` dans `mod_file/romfs/` à leur chemin RomFS. Par exemple, `mod_file/romfs/StageData/MonStage.byml.yaml` devient `StageData/MonStage.byml` au format BYML de Super Mario Odyssey. Un fichier nommé `MonStage.yaml` devient `MonStage.byml`. Les fichiers de `mod_file/yaml/` restent également compilés.

Au démarrage, le module ExLaunch pré-lit les fichiers BYML générés via RomFS. Les autres fichiers de `mod_file/romfs/` sont copiés tels quels dans le mod.
