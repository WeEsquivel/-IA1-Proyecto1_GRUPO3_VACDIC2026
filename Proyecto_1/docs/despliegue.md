# Despliegue en la nube (AWS EC2 + Docker Compose)

Esta guía deja el sistema accesible desde una dirección IP pública. La aplicación corre en un contenedor Docker en una máquina virtual (instancia EC2) con Ubuntu Server (probado en 26.04 LTS).

```
Navegador ──> http:80 ──> Security Group ──> EC2 (Ubuntu) ──> Docker Compose ──> contenedor logic-detective (FastAPI + SWI-Prolog, puerto 8000)
```

## Acceso al sistema desplegado

IP pública asignada (Elastic IP, fija): **`13.184.5.43`**

| Qué | Dirección |
|---|---|
| Aplicación | http://13.184.5.43/ |
| Comprobar que está viva | http://13.184.5.43/salud (debe mostrar `{"estado":"ok"}`) |
| Documentación de la API | http://13.184.5.43/docs |
| SSH (solo quien tenga la `.pem` y esté en la IP permitida) | `ssh -i parClaveLogic.pem ubuntu@13.184.5.43` |

Para validar desde cualquier computadora o celular, abrir la aplicación y la dirección `/salud`. Para validar por línea de comandos:

```bash
curl http://13.184.5.43/salud
```

Detalles de la instancia: región `us-east-2` (Ohio), instancia `logic-detective-grupo3` (`i-0e2c4b4b69af5bddf`), tipo `t2.micro`. Si la instancia se elimina o la IP elástica se libera, esta dirección deja de funcionar.

Archivos que intervienen (todos en `Proyecto_1/`):

| Archivo | Para qué sirve |
|---|---|
| `Dockerfile` y `docker-compose.yml` | Construyen y levantan la aplicación. El puerto público sale de la variable `PUERTO` (por defecto 8000). |
| `despliegue/desplegar.sh` | Instala Docker, clona o actualiza el repositorio y levanta la aplicación. Se puede correr de nuevo para actualizar. |
| `despliegue/cloud-init.yaml` | "User data" de la instancia: ejecuta lo anterior solo, la primera vez que arranca. |

## 1. Crear la instancia

Los nombres de la consola pueden variar un poco según el idioma y la versión. Región usada: **US East (Ohio), `us-east-2`**.

**Paso 1.** En la página de inicio de la consola de AWS, abrir el servicio **EC2**.

![Consola de AWS: abrir EC2](../despliegue/Imgs/1.png)

**Paso 2.** En el panel de EC2, entrar a **Instancias** (menú de la izquierda).

![Panel de EC2: ir a Instancias](../despliegue/Imgs/2.png)

**Paso 3.** Pulsar **Lanzar instancias**.

![Botón Lanzar instancias](../despliegue/Imgs/3.png)

**Paso 4.** Poner el nombre y elegir la imagen **Ubuntu** (Ubuntu Server LTS, 64 bits x86; se probó con la 26.04).

![Nombre de la instancia e imagen Ubuntu](../despliegue/Imgs/4.png)

**Paso 5.** Elegir el par de claves (`.pem`) y el grupo de seguridad. El par de claves sirve para entrar por SSH si algo falla. Si el grupo de seguridad aún no existe, usar **Crear un grupo de seguridad**; en la captura se reutilizó uno existente.

![Par de claves y grupo de seguridad](../despliegue/Imgs/5.png)

Valores usados:

| Campo | Valor |
|---|---|
| Name | `logic-detective-grupo3` |
| Imagen (AMI) | Ubuntu Server LTS (64 bits, x86) |
| Instance type | `t2.micro` (o `t3.micro`, el que la consola marque como elegible para la capa gratuita) |
| Key pair | Un par RSA `.pem` (aquí `parClaveLogic`). Guardar el archivo y no subirlo al repositorio. |
| Security group | Con las reglas de entrada de la tabla siguiente |
| Storage | 8 GiB por defecto alcanzan; en el despliegue se creó además un swap de 2 GB |

Reglas de entrada del grupo de seguridad:

| Tipo | Puerto | Origen | Motivo |
|---|---|---|---|
| SSH | 22 | **My IP** | Administrar la VM. No abrirlo a todo internet. |
| HTTP | 80 | Anywhere (`0.0.0.0/0`) | Que el tutor y el equipo abran la aplicación. |

**Paso 6.** Bajar hasta **Detalles avanzados** y desplegarlo.

![Sección Detalles avanzados](../despliegue/Imgs/6.png)

**Paso 7.** Al final de esa sección, en **Datos de usuario** (User data), pegar completo el contenido de `Proyecto_1/despliegue/cloud-init.yaml`.

![Datos de usuario con #cloud-config en la primera línea](../despliegue/Imgs/7.png)

> **Advertencia:** la **primera línea** debe ser exactamente `#cloud-config`, como se ve en la captura. Si al pegar se pierde, cloud-init ignora todo el contenido (en el registro del sistema aparece `Unhandled non-multipart (text/x-not-multipart) userdata`) y la aplicación no se instala. Si pasa, usar la alternativa manual del paso 6 de esta guía.

**Paso 8.** Pulsar **Lanzar instancia** y esperar a que el estado sea **En ejecución** con 2/2 comprobaciones.

> Mientras los cambios no estén en `main`, `cloud-init.yaml` apunta a la rama del issue (`RAMA=devops/issue-33-Despliegue-en-AWS`). Esa rama debe estar **subida a GitHub** (`git push`) antes de crear la instancia, porque la VM la clona desde ahí. Al integrar el PR la rama se borra: desde entonces hay que cambiar `RAMA` a `main` en ese archivo, y para actualizar una VM ya creada correr `sudo RAMA=main bash /opt/logic-detective/Proyecto_1/despliegue/desplegar.sh`.

## 2. Fijar la IP pública

Una IP pública normal cambia cada vez que la instancia se detiene y se vuelve a iniciar. Para que la dirección entregada no cambie, en el menú de la izquierda de EC2 (Red y seguridad) abrir **Direcciones IP elásticas**:

1. **Asignar la dirección IP elástica** > **Asignar**.
2. Seleccionar la IP nueva > **Acciones** > **Asociar la dirección IP elástica** > elegir la instancia > **Asociar**.

Una Elastic IP sin instancia asociada se cobra: liberarla al terminar.

Resultado: la instancia en ejecución muestra la IP elástica en su fila.

![Instancia en ejecución con IP elástica 13.184.5.43](../despliegue/Imgs/8.png)

Y en la lista de IP elásticas aparece asociada al ID de la instancia.

![IP elástica asociada a la instancia](../despliegue/Imgs/9.png)

IP pública usada en la entrega: **`http://13.184.5.43`**.

## 3. Esperar y comprobar

La primera vez tarda de 5 a 10 minutos (instala Docker y construye la imagen). Se puede seguir el avance entrando por SSH:

```bash
ssh -i clave.pem ubuntu@13.184.5.43
tail -f /var/log/despliegue.log
```

Termina con `Estado del contenedor: healthy` y una línea `Abrir: http://<IP>`.

> Para entrar por SSH desde tu computadora, la regla SSH del grupo de seguridad debe incluir tu IP actual. Si la consola de AWS ("Connect" > EC2 Instance Connect) no conecta, es porque esa regla solo permite tu IP: usar SSH con la clave `.pem` desde tu terminal.

Comprobaciones, desde cualquier navegador:

| Dirección | Debe mostrar |
|---|---|
| `http://13.184.5.43/` | La pantalla de inicio de Logic Detective |
| `http://13.184.5.43/salud` | `{"estado":"ok"}` |
| `http://13.184.5.43/docs` | La documentación de la API |

Estado del contenedor, dentro de la VM:

```bash
sudo docker compose -f /opt/logic-detective/Proyecto_1/docker-compose.yml ps
```

## 4. Prueba por otro integrante

Criterio de aceptación: la prueba la hace alguien que **no** creó la VM, desde su propia red. Paso a paso:

1. Abrir `http://13.184.5.43/` y verificar que carga.
2. Entrar al caso 1, descubrir los hallazgos y comprobar que el diagnóstico probable es **dengue** y que aparece la contradicción entre `d2` y `e5`.
3. Abrir `http://13.184.5.43/salud` y comprobar `{"estado":"ok"}`.
4. Anotar el resultado en la tabla siguiente y avisar en el PR.

| Fecha | IP o URL | Probó | Resultado |
|---|---|---|---|
| | | | |

## 5. Actualizar una versión nueva

Por SSH, en la VM:

```bash
sudo bash /opt/logic-detective/Proyecto_1/despliegue/desplegar.sh
```

Descarga el último `main`, reconstruye la imagen y reinicia el contenedor. Para otra rama: `sudo RAMA=nombre-de-la-rama bash ...`.

## 6. Desplegar sin cloud-init (alternativa manual)

Con la instancia ya creada, por SSH. Es lo que se hizo en la entrega, porque el `#cloud-config` se perdió al pegar el User data:

```bash
sudo apt-get update && sudo apt-get install -y git
sudo git clone --depth 1 --branch devops/issue-33-Despliegue-en-AWS https://github.com/WeEsquivel/-IA1-Proyecto1_GRUPO3_VACDIC2026.git /opt/logic-detective
sudo RAMA=devops/issue-33-Despliegue-en-AWS bash /opt/logic-detective/Proyecto_1/despliegue/desplegar.sh
```

Cuando la rama esté integrada en `main`, quitar `--branch ...` y `RAMA=...`.

O, ya con Docker instalado, a mano:

```bash
cd /opt/logic-detective/Proyecto_1
echo "PUERTO=80" > .env
sudo docker compose up -d --build
```

## 7. Operación

| Acción | Comando (en `/opt/logic-detective/Proyecto_1`) |
|---|---|
| Estado y salud | `sudo docker compose ps` |
| Ver registros | `sudo docker compose logs -f` |
| Reiniciar | `sudo docker compose restart` |
| Volver al estado original (borra cambios hechos desde administración) | `sudo docker compose up -d --force-recreate` |
| Detener | `sudo docker compose down` |

El contenedor tiene `restart: unless-stopped` y Docker arranca con el sistema, así que la aplicación vuelve sola si la VM se reinicia.

## 8. Seguridad y costos

* **La pantalla de administración y su API (`/api/admin/...`) no tienen autenticación.** Con el puerto 80 abierto a internet, cualquiera con la dirección puede agregar o borrar medicamentos y casos. Los cambios viven solo dentro del contenedor y se descartan con `--force-recreate`, pero conviene: compartir la IP solo con el equipo y el tutor, y volver al estado original justo antes de la calificación.
* Si se conoce la IP de quien va a probar, se puede limitar la regla HTTP a esa IP en vez de `0.0.0.0/0`.
* El puerto 22 solo para **My IP**. La clave `.pem` no se sube al repositorio.
* La aplicación usa HTTP sin cifrar; no se debe ingresar ningún dato real de pacientes.
* Costos: revisar que la cuenta tenga capa gratuita o créditos. Al terminar la calificación: **Terminate instance** y **Release** de la Elastic IP.

## 9. Problemas comunes

| Síntoma | Causa probable | Qué hacer |
|---|---|---|
| La IP no abre y el navegador se queda esperando | Falta la regla HTTP 80 en el grupo de seguridad | EC2 > Security Groups > Inbound rules > agregar HTTP 80 |
| Abre `/salud` por SSH pero no desde fuera | Lo mismo, o la instancia cambió de IP | Revisar el grupo de seguridad y usar la Elastic IP |
| `desplegar.sh` termina con "no quedó saludable" | El contenedor falló al arrancar | `sudo docker compose logs --tail 80` |
| La construcción se corta con `Killed` | Se acabó la memoria | Confirmar que existe el swap (`swapon --show`) y repetir el script |
| No aparece `/var/log/despliegue.log` | cloud-init no corrió o falló | `sudo cat /var/log/cloud-init-output.log` |
| `bash\r: No such file` o `$'\r': command not found` | El script se guardó con saltos de línea de Windows | `.gitattributes` fuerza LF; volver a clonar o `sed -i 's/\r$//' despliegue/desplegar.sh` |
| Cambió la IP después de detener la instancia | No se usó Elastic IP | Asociar una Elastic IP (paso 2) |
| `/salud` se queda cargando y nunca responde, y el grupo de seguridad está bien | El User data no empezaba con `#cloud-config` y no se ejecutó | Ver el registro de consola de la instancia (Actions > Monitor and troubleshoot > Get system log) y usar el paso 6 |
| "No se pudo conectar a la instancia" desde el botón Connect de la consola | La regla SSH solo permite tu IP, no la de la consola | Entrar por SSH con la `.pem` desde tu terminal |
