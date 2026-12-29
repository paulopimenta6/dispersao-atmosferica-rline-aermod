window.addEventListener("load", function () {
    if (!window.L) return;
    const map = __MAP__;
    const data = __DATA__;
    const byId = id => document.getElementById(id);
    const metric = byId("metric");
    const hour = byId("hour");
    const opacity = byId("opacity");
    const number = new Intl.NumberFormat("pt-BR", {maximumSignificantDigits: 5});
    const hourly = data.variables.length;
    const compact = window.matchMedia("(max-width: 720px)").matches;
    let current;
    let selected;
    let timer;

    byId("info").textContent = data.title;
    byId("tools").hidden = false;
    data.variables.forEach((variable, i) => metric.add(new Option(variable.name, i)));
    metric.add(new Option("RLINE · evolução horária", hourly));
    metric.value = 1;
    hour.max = data.hours.length - 1;
    byId("sample").textContent = data.cells.length + " de " + data.total +
        " receptores · valor no centro de cada célula" +
        (data.timeStep > 1 ? " · intervalo de " + data.timeStep + " registros" : "");

    // Abaixo dos vetores de contexto para que a via possa ser consultada.
    map.createPane("concentrations").style.zIndex = 370;
    const renderer = L.canvas({pane: "concentrations"});
    const marker = L.circleMarker([0, 0], {
        radius: 6, color: "white", weight: 2, fillColor: "#193348", fillOpacity: 1,
        interactive: false
    });
    const cells = data.cells.map((corners, index) => {
        const cell = L.polygon(corners.slice(0, 4), {renderer, stroke: false}).addTo(map);
        cell.on("click", () => {
            selected = index;
            marker.setLatLng(corners[4]).addTo(map);
            readPoint();
        });
        return cell;
    });
    if (compact) {
        byId("atlas").open = false;
    } else {
        const bounds = L.latLngBounds(data.cells.flat());
        map.fitBounds(bounds, {paddingTopLeft: [365, 35], paddingBottomRight: [190, 50]});
    }
    L.control.zoom({position: "bottomright"}).addTo(map);

    function readPoint() {
        if (selected === undefined) {
            byId("reading").textContent = "Clique em uma célula para consultar o receptor.";
            return;
        }
        const pos = data.cells[selected][4];
        const value = current.values[selected];
        const magnitude = value === null ? "Sem valor definido" : number.format(value) + " " + current.unit;
        byId("reading").textContent = magnitude + " · " + pos[0].toFixed(6) + "°, " + pos[1].toFixed(6) + "°";
    }

    function update() {
        const temporal = Number(metric.value) === hourly;
        byId("time").hidden = !temporal;
        if (temporal) {
            current = {values: data.hours[hour.value], low: 0, high: data.maxHourly,
                       palette: "inferno", unit: "µg/m³"};
            const wind = data.wind[hour.value];
            byId("period").textContent = wind.periodo;
            const direction = wind.direcao_de_graus;
            byId("wind-arrow").style.visibility = direction === null ? "hidden" : "visible";
            byId("wind-arrow").style.transform = "rotate(" + (direction + 180) + "deg)";
            byId("wind").textContent = wind.velocidade_m_s === null ? "Vento indisponível" :
                "Vento de referência · " + number.format(wind.velocidade_m_s) + " m/s" +
                (direction === null ? "" : " · de " + number.format(direction) + "°");
        } else {
            current = data.variables[metric.value];
        }
        const colors = data.palettes[current.palette];
        byId("bar").style.background = "linear-gradient(to right," + colors.join(",") + ")";
        byId("values").replaceChildren();
        const low = Math.cbrt(current.low);
        const range = Math.cbrt(current.high) - low;
        for (const value of [current.low, (low + range/2)**3, current.high]) {
            const label = document.createElement("span");
            label.textContent = number.format(value);
            byId("values").appendChild(label);
        }
        byId("units").textContent = current.unit + " · escala de raiz cúbica" +
            (current.values.includes(null) ? " · cinza = sem dado" : "");
        cells.forEach((cell, index) => {
            const value = current.values[index];
            const position = Math.round(100 * (Math.cbrt(value) - low) / range);
            cell.setStyle({fillOpacity: opacity.value / 100, fillColor: value === null ? "#aab4bf" : colors[position]});
        });
        readPoint();
    }
    function stop() {
        clearInterval(timer);
        timer = undefined;
        byId("play").textContent = "Reproduzir";
    }
    byId("play").onclick = () => {
        if (timer !== undefined) return stop();
        if (hour.value === hour.max) hour.value = 0;
        update();
        byId("play").textContent = "Pausar";
        timer = setInterval(() => {
            hour.value = Number(hour.value) + 1;
            update();
            if (hour.value === hour.max) stop();
        }, 750);
    };
    metric.onchange = () => { stop(); update(); };
    hour.oninput = update;
    opacity.oninput = update;
    update();
});
