# Controlador de Dispositivos de Red

Aplicación de escritorio en Python (Tkinter) que escanea tu red WiFi/LAN
y permite realizar acciones básicas sobre cada dispositivo encontrado.

## ¿Qué hace exactamente?

1. **Escanear**: detecta automáticamente tu red local (p. ej. `192.168.1.0/24`)
   y busca qué IPs están activas, usando ARP (si tienes permisos de
   administrador y `scapy` instalado) o un barrido por ping como alternativa.
2. Para cada dispositivo muestra: IP, MAC, nombre de host (si lo expone) y
   qué puertos/servicios comunes tiene abiertos (web, SSH, impresora, cámara...).
3. Permite:
   - **Ping**: comprobar si sigue activo.
   - **Wake-on-LAN**: encender remotamente un PC apagado (si lo soporta).
   - **Abrir panel web**: abre en tu navegador la IP del dispositivo si
     tiene un puerto HTTP/HTTPS abierto (routers, NAS, cámaras, impresoras...).
   - **SSH**: ejecutar un comando remoto si el dispositivo tiene SSH abierto
     y le das sus credenciales (útil para un Raspberry Pi, NAS o servidor Linux
     de tu propia red).

## Instalación

```bash
pip install -r requirements.txt
```

En Windows también necesitas tener instalado **Npcap** (https://npcap.com/)
para que `scapy` pueda hacer ARP real. Si no lo tienes, la app usa
automáticamente el modo de ping como alternativa (no necesita nada extra).

## Ejecución

```bash
python main.py
```

## Descargar el programa

- En Windows, abre la sección **Releases** del repositorio y descarga
  `ControladorRed.exe`.
- Para publicar una versión nueva, crea y sube una etiqueta desde Git:

```bash
git tag v1.0.0
git push origin v1.0.0
```

GitHub Actions compilará el ejecutable automáticamente y lo añadirá a un
Release llamado `v1.0.0`. También puedes iniciar la compilación manualmente
desde la pestaña **Actions** usando **Build and release Windows app**.

En Linux/Mac, para que el escaneo ARP funcione mejor, ejecuta con permisos
de administrador:

```bash
sudo python3 main.py
```

(Sin `sudo` la app sigue funcionando, pero usa el modo de ping en vez de ARP).

## Limitaciones importantes (léelo)

No existe un protocolo universal para "controlar cualquier dispositivo
inteligente". Cada fabricante (bombillas, enchufes, TVs, altavoces...) usa su
propia app/API. Lo que esta aplicación ofrece es lo que **sí** es estándar en
cualquier red doméstica:

- Descubrimiento de dispositivos.
- Ping / comprobación de actividad.
- Wake-on-LAN (encender PCs compatibles).
- Acceso al panel web de administración (routers, NAS, impresoras, cámaras IP).
- Ejecución de comandos por SSH (equipos Linux/Raspberry Pi/NAS).

Si tienes dispositivos concretos (Philips Hue, TP-Link Kasa, Chromecast,
Google Home, Alexa, Xiaomi, etc.) dímelo y te añado un módulo específico para
cada marca, ya que cada una requiere su propia librería o API.

## Estructura de archivos

- `main.py` — interfaz gráfica y lógica de la aplicación.
- `scanner.py` — descubrimiento de dispositivos (ARP/ping) y detección de puertos.
- `wol.py` — envío de paquetes mágicos Wake-on-LAN.
- `requirements.txt` — dependencias.

## Donaciones (Bitcoin / Electrum)

Si quieres apoyar el proyecto:

**Dirección BTC:** `bc1q5amteyf72lzvwtsreq4swje52musen6x83qmly`

![QR Donación Bitcoin Electrum](donation-electrum-qr.png)
