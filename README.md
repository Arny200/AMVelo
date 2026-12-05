# AMVelo — private bike maps

AMVelo estimates bicycle moving time from a user's cycling history when available, or a typical 16 km/h pace otherwise. People can create separate accounts and import a Strava archive ZIP. Routes and place search are limited to the island of Ireland, including Northern Ireland. A signed-in user can access only their own activities and profile; private API responses are not cached. Passwords are stored as Werkzeug password hashes, and archive uploads, activity names, route polylines, and opt-in shared route/location data are encrypted in the database using a key derived from the stable `SECRET_KEY`.

The detailed island outline in `static/ireland-boundary.geojson` is derived from [OpenStreetMap relation 7681896](https://www.openstreetmap.org/relation/7681896) and shared by the browser map and server-side route validation. The greenways overlay in `static/greenways.geojson` is an OpenStreetMap snapshot (14 October 2026) of mapped, named Irish greenway paths, including Cork Harbour, Cork Marina to Passage West, Passage Railway, Carrigaline to Crosshaven (mapped in OSM as the connected Old Crosshaven Railway Path), and North Kerry Greenways. It is not a live feed or a guaranteed inventory: coverage depends on routes contributors have mapped and named, and unmapped or proposed connections are not inferred. Both data sets are available under the [Open Database License (ODbL)](https://www.openstreetmap.org/copyright). The map uses CARTO light and dark basemaps based on OpenStreetMap data, and supports account-saved theme and greenways visibility preferences.

## Run locally

Use Python 3.10 or newer.

```powershell
py -m pip install -r requirements.txt
py .\1.py
```

Open `http://localhost:5000` and choose **Create account**. The development secret key is generated in the ignored `instance` directory on first run. Keep that file and the SQLite database together, private, and backed up; losing the key means encrypted archive and route data cannot be decrypted.

## Import a Strava archive

1. Sign in or create your account.
2. In Windows Explorer, select the extracted Strava export's `activities.csv` and `activities` folder, then create a ZIP file. You can also zip the whole export folder.
3. In AMVelo, select that ZIP in **Import your Strava archive**.

The importer reads the activity CSV and cycling `.gpx` / `.fit.gz` tracks, and accepts either a ZIP containing the export files at its root or inside one containing folder. It does not extract uploaded files to a public directory. The latest uploaded ZIP is encrypted in the database for account download; it ignores the separate profile, social, health, privacy-zone, and other export files when importing activities. Cycling summaries are retained for pace estimates; parsed route polylines and activity names are encrypted in the database and shown only to their account. Accounts can import the same Strava activity IDs without colliding.

Uploads are limited to 100 MB, 5,000 files, and 500 MB uncompressed; individual track files are limited to 20 MB. An archive is a snapshot. Re-import a newer archive to update your ride history.

AMVelo uses archive uploads only and no longer connects to Strava through OAuth. Any legacy Strava tokens found in an existing database are cleared at startup. If you previously authorized AMVelo, revoke that authorization from your Strava account's connected-app settings as well.

## Opening on a phone locally

For testing on the same trusted home network, set `HOST` to `0.0.0.0` and open `http://COMPUTER-IP:5000` on the phone. Allow Windows Firewall access only on a private network. Do not port-forward this development server or expose it publicly. Browser geolocation requires HTTPS; without it, tap the map to set a start point.

## Public deployment checklist

This source is a small application, not a managed production service. Before inviting public users:

- Serve it only behind a correctly configured HTTPS reverse proxy and a production WSGI server. Do not use Flask's development server or debug mode.
- Set `PUBLIC_DEPLOYMENT=1` and a stable, random `SECRET_KEY` of at least 32 characters. Public-deployment mode enables secure session cookies and refuses to start without the secret or with debug mode.
- For durable data on Render, provision a managed PostgreSQL database such as Supabase and set Render's `DATABASE_URL` to its **Postgres connection URI**. In Supabase, copy the URI from **Project Settings → Database → Connect**; use the connection/pooler URI with SSL enabled. Do not use the Supabase project URL (`SUPABASE_URL`), anon/service-role key, or any `https://...supabase.co` URL as `DATABASE_URL`. Render's local filesystem is ephemeral, so the app uses PostgreSQL when `DATABASE_URL` is set and otherwise refuses to start on Render without a persistent disk. Keep the database URI private. Existing SQLite data is not automatically imported into PostgreSQL.
- Use the WSGI entry point with a production server, for example `waitress-serve --listen=127.0.0.1:5000 wsgi:app` behind the HTTPS proxy. Do not expose the WSGI server port directly to the internet.
- Keep local SQLite files, database credentials, backups, and the signing/encryption key out of the web root and restrict filesystem access to the service account. Back up the key and database together.
- Set up tested backup, restore, monitoring, and incident response. The application operator can access its server and database; account separation protects users from other ordinary website users, not from a compromised host or privileged server operator.
- Review account registration, abuse protection behind your chosen reverse proxy, retention, and applicable privacy/legal obligations before advertising the service. Registration is self-service and currently does not verify email addresses.
- Follow the terms and limits of every map/routing/geocoding/weather provider you use.

Every account's ride data, stats, route API, imports, bike service records, and tyre tracking are scoped to its authenticated account. Anonymous visitors cannot read those endpoints. Start and destination points are checked against the island boundary both in the browser and by the route API. Deleting an account requires its password and removes that account's app data.

## Location and external providers

The application does not publish an activity feed or allow one account to fetch another account's routes. Route sharing is an explicit exception: when a rider creates a share link, anyone with that link can view the selected route, the rider's current location while navigation is running, and route progress. The link remains available, including the last reported location after navigation ends, until the rider chooses **Stop sharing**. Treat the link as public and revoke it when it is no longer needed. For bicycle routing, the app sends the route's start, stops, and destination coordinates to the configured OpenStreetMap routing service. Place search sends the search text to OpenStreetMap's Nominatim service; the duration-based destination finder queries Overpass for nearby named places and sends their coordinates to the bicycle-routing service; current weather for the map centre and route samples, return-at-sunset times, and sampled route elevations are requested from Open-Meteo. Bike make/model image lookup sends the search text to Wikimedia Commons; selected images link to their Commons file page for attribution and licensing. The optional aircraft Easter egg sends the map centre and search radius to ADSB.lol and displays its live aircraft reports. OpenStreetMap and CARTO receive requests for the map tiles displayed in the browser. Map data attribution is shown on the map and follows the [OpenStreetMap attribution terms](https://www.openstreetmap.org/copyright) and [CARTO attribution requirements](https://carto.com/attributions). These providers and your hosting provider may process connection or request data under their own policies. Review those policies if the locations are especially sensitive.

`instance/rides.sqlite3` is the default private database path. Override it with `BIKE_MAP_DATABASE`, or set `DATABASE_URL` to use PostgreSQL. Route polylines, activity names, shared route data, and saved archive ZIPs are encrypted in the database; other account/activity summary fields are also stored there. The signed-in **My stats** section summarizes that account's rides, bike profile, service log, and front/rear tyre distance; favorite places are private to the same account. The **Explore** section searches nearby named towns and villages and estimates an out-and-back time using that account's historical pace, falling back to 16 km/h when no rides have been imported. Route alternatives are supplied by the bicycle-routing provider. AMVelo labels the quickest alternative, the least and most climbing alternatives (when elevation samples are available), and the route with the least distance on signed M/N/R roads as "quieter roads." Route segments are colored from downhill blue through flat green to moderate yellow and steep red. The elevation profile samples Open-Meteo heights along the selected route and distinguishes uphill from downhill sections. The provider does not support hard road-class exclusions, so a brief main-road connection can remain and road labels depend on provider step references. Ride time uses the account's median speed from up to 30 rides in the last year, falling back to all available rides when fewer than three recent rides are available. A rider can add up to five manual route waypoints to guide bicycle routing. When a route has no intermediate stops, AMVelo also checks the account's stored cycling-track history for matching routes. Select **Start navigation** to follow the highlighted route using live browser GPS; use **Navigate the return leg** to switch to a planned return route. When a return-home deadline is active, navigation updates the required average speed using the remaining route, return leg, and selected comfort margin. Keep the phone awake and allow location access for live guidance. Departure times can be set directly with the clock-style time picker, or AMVelo can calculate a departure schedule backwards from a chosen return deadline or local sunset; reverse planning assumes no break at the destination. Estimates exclude stops, traffic lights, and live road conditions. Wind and weather are current conditions at route samples or the map centre, not forecasts for the estimated arrival time.
