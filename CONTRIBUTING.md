# Colaboración

## Arranque con las ramas ya preparadas (archivo .bundle)

El paquete Git contiene main y las cuatro ramas sobre un único commit. Desde la carpeta de descargas, clonar el paquete en una carpeta vacía. Tras crear el repositorio vacío en GitHub, publicar todas las ramas sin reescribir historial:

```bash
git clone Retail-Intelligence-UNI.bundle Retail-Intelligence-UNI
cd Retail-Intelligence-UNI
git branch -r
git remote rename origin paquete
git remote add origin https://github.com/USUARIO/Retail-Intelligence-UNI.git
git push -u origin main
git push origin main:refs/heads/feature/data-engineering main:refs/heads/feature/customer-clustering main:refs/heads/feature/association-mining main:refs/heads/feature/segment-patterns
```

Los demás integrantes clonan desde GitHub como se indica abajo. Si el equipo inicia sin GitHub, cada integrante puede clonar el bundle y cambiar a su rama con git switch. La publicación de ramas y revisión con PR requieren acceso al repositorio remoto.

## Inicialización alternativa desde el ZIP

Desde la carpeta extraída, crear un repositorio vacío en GitHub llamado Retail-Intelligence-UNI, invitar a los tres colaboradores y sustituir USUARIO por el propietario. Si ya hay historial, clonar ese repositorio y añadir los archivos mediante un PR; no reinicializar ni forzar el envío.

```bash
git init -b main
git add .
git diff --cached --stat
git commit -m "Preparar infraestructura reproducible y contratos v1"
git remote add origin https://github.com/USUARIO/Retail-Intelligence-UNI.git
git push -u origin main
```

**Crear las cuatro ramas remotas desde el mismo commit** (una vez, tras subir main):

```bash
git push origin main:refs/heads/feature/data-engineering main:refs/heads/feature/customer-clustering main:refs/heads/feature/association-mining main:refs/heads/feature/segment-patterns
```

## Flujo de cada integrante

Clonar, entrar en la carpeta y ejecutar la instalación del README. Ejemplo para I3:

```bash
git clone https://github.com/USUARIO/Retail-Intelligence-UNI.git
cd Retail-Intelligence-UNI
git switch feature/association-mining
git fetch origin
git merge origin/main
```

I1 usa feature/data-engineering; I2 feature/customer-clustering; I4 feature/segment-patterns. Cada integrante edita su cuaderno, módulo y sección del paper. Mantener cambios pequeños y borrar salidas de celdas antes de subir. Tras probar:

```bash
git status
git add -p
git status
git commit -m "Describir el cambio y su prueba"
git push
```

Añadir archivos nuevos explícitamente con git add RUTA. En GitHub abrir PR de la rama hacia main. Enlazar el Issue y pedir revisión de quien consuma la salida. Tras incorporar I1, I2 e I3 actualizan sus ramas con fetch y merge; I4 integra esas revisiones antes de ejecutar en UCI. Si GitHub ofrece borrar la rama, conservarla mientras continúe el trabajo de ese integrante.

## Definición de terminado

El PR indica origen, comando reproducible, configuración, pruebas, entradas/salidas, conteos y limitaciones. Ejecutar unittest y smoke_notebooks según README. Añadir una prueba si cambia un contrato o se corrige una inconsistencia. Adjuntar manifiesto o referencia accesible cuando existan cifras UCI. Si se toca un esquema, abrir Issue antes, explicar motivo, consumidores y migración, actualizar versión del TOML, documentación, productores, lectores, fixture y pruebas en el mismo cambio acordado con los afectados.

## Tablero

Usar una fila de docs/issues.csv por Issue. Copiar título, responsable, dependencia y aceptación al cuerpo; asignar la cuenta real del integrante. Añadir los Issues al Project con campos Responsable, Fase y Estado (Pendiente, En curso, En revisión, Terminado). Los IDs del CSV son claves internas estables; enlazar los números reales tras la creación. El conjunto de ensayos sintéticos permite comenzar todas las tareas de diseño inmediatamente; las dependencias del tablero son puertas de integración real.

Hito 1: cuatro ramas, entorno y contratos verificados. Hito 2: exportación I1 e integración independiente I2/I3. Hito 3: comparación I4, repetición limpia, paper y ensayo. La meta de 48 h de la guía es una referencia de organización.
