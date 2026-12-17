# Export Natural Earth 1:50m countries (ordinary map) to GeoJSON.
# Run from the project root: Rscript scripts/02_baixa_mapa_comum.R
suppressMessages({library(sf); library(rnaturalearth)})
sf_use_s2(FALSE)
w <- st_make_valid(ne_countries(scale = 50, returnclass = "sf"))
w <- w[w$name != "Antarctica", c("name", "iso_a2_eh", "adm0_a3", "sov_a3", "continent")]
dir.create("dados/brutos/natural_earth", showWarnings = FALSE, recursive = TRUE)
f <- "dados/brutos/natural_earth/paises_50m.geojson"
if (file.exists(f)) file.remove(f)
st_write(w, f, quiet = TRUE)
cat(nrow(w), "units\n")
