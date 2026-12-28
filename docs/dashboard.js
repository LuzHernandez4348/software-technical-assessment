
let anomalyRecords = [];

function setText(id, value) {

    const element = document.getElementById(id);

    element.textContent = value;

}


function formatNumber(value, decimals = 0) {

    if (value === null || value === undefined) {
        return "N/A";
    }

    return Number(value).toLocaleString("en-US", {
        minimumFractionDigits: decimals,
        maximumFractionDigits: decimals
    });

}


function renderOverview(data) {

    const metrics = data.metrics;

    const anomaly = data.anomaly_detection;

    let dataQuality = null;

    if (metrics.total_records > 0) {

        dataQuality = (
            metrics.valid_records /
            metrics.total_records
        ) * 100;

    }

    setText(
        "total-records",
        formatNumber(metrics.total_records)
    );

    setText(
        "data-quality",
        dataQuality === null
            ? "N/A"
            : formatNumber(dataQuality, 2) + "%"
    );

    setText(
        "average-cycle-time",
        formatNumber(metrics.average_cycle_time, 2)
    );

    setText(
        "total-defects",
        formatNumber(metrics.total_defects)
    );

    setText(
        "operational-records",
        formatNumber(anomaly.available_records)
    );

    if (anomaly.status === "completed") {

        setText(
            "hybrid-anomalies",
            formatNumber(anomaly.hybrid_anomalies)
        );

    } else {

        setText("hybrid-anomalies", "N/A");

    }

}

async function loadAnomalyReport() {

    try {

        const response = await fetch(
            "data/local/anomaly_report.csv"
        );

        if (!response.ok) {

            throw new Error(
                `HTTP error: ${response.status}`
            );

        }

        const csvText = await response.text();

        const parsedData = Papa.parse(csvText, {

            header: true,

            dynamicTyping: true,

            skipEmptyLines: "greedy"

        });

        if (parsedData.errors.length > 0) {

            throw new Error(
                "Invalid anomaly report CSV."
            );

        }

        anomalyRecords = parsedData.data;

        populateAnomalyFilters();

        renderAnomalyTable();

    } catch (error) {

        console.error(error);

        setText(
            "anomaly-table-status",
            "Unable to load anomaly report."
        );

    }

}

function populateAnomalyFilters() {

    const machineFilter =
        document.getElementById("machine-filter");

    const methodFilter =
        document.getElementById("method-filter");

    const machines = new Set();

    const methods = new Set();

    for (const record of anomalyRecords) {

        machines.add(record["Machine ID"]);

        methods.add(record["Detection Method"]);

    }

    machineFilter.options.length = 1;

    methodFilter.options.length = 1;

    for (const machine of [...machines].sort()) {

        const option =
            document.createElement("option");

        option.value = machine;

        option.textContent = machine;

        machineFilter.appendChild(option);

    }

    for (const method of [...methods].sort()) {

        const option =
            document.createElement("option");

        option.value = method;

        option.textContent = method;

        methodFilter.appendChild(option);

    }

}


function filterAnomalyRecords() {

    const selectedMachine =
        document.getElementById(
            "machine-filter"
        ).value;

    const selectedMethod =
        document.getElementById(
            "method-filter"
        ).value;

    const filteredRecords = [];

    for (const record of anomalyRecords) {

        const machineMatches = (

            selectedMachine === "all" ||

            record["Machine ID"] === selectedMachine

        );

        const methodMatches = (

            selectedMethod === "all" ||

            record["Detection Method"] === selectedMethod

        );

        if (machineMatches && methodMatches) {

            filteredRecords.push(record);

        }

    }

    return filteredRecords;

}

function createTableCell(
    row,
    value,
    className = ""
) {

    const cell = document.createElement("td");

    cell.textContent = value ?? "N/A";

    if (className !== "") {

        cell.className = className;

    }

    row.appendChild(cell);

}


function renderAnomalyTable() {

    const filteredRecords =
        filterAnomalyRecords();

    const tableBody =
        document.getElementById(
            "anomaly-table-body"
        );

    tableBody.replaceChildren();

    for (const record of filteredRecords) {

        const row = document.createElement("tr");

        createTableCell(
            row,
            record["Record Index"]
        );

        createTableCell(
            row,
            record["Timestamp"]
        );

        createTableCell(
            row,
            record["Machine ID"]
        );

        createTableCell(
            row,
            record["Product ID"]
        );

        createTableCell(
            row,
            formatNumber(record["Cycle Time"], 2)
        );

        createTableCell(
            row,
            record["Production Status"]
        );

        createTableCell(
            row,
            record["Defect Count"]
        );

        let temperatureClass = "";

        if (
            record["Temperature Outlier"] === true
        ) {

            temperatureClass = "temperature-alert";

        }

        createTableCell(
            row,
            formatNumber(record["Temperature"], 2),
            temperatureClass
        );

        createTableCell(
            row,
            formatNumber(record["Anomaly Score"], 6)
        );

        const method = record["Detection Method"];

        let methodClass = "method-ml";

        if (method === "Temperature IQR") {

            methodClass = "method-iqr";

        } else if (method === "Both") {

            methodClass = "method-both";

        }

        createTableCell(
            row,
            method,
            methodClass
        );

        tableBody.appendChild(row);

    }

    setText(
        "anomaly-table-status",
        `Showing ${filteredRecords.length} of ` +
        `${anomalyRecords.length} anomalies.`
    );

}

function initializeAnomalyFilters() {

    const machineFilter =
        document.getElementById("machine-filter");

    const methodFilter =
        document.getElementById("method-filter");

    const resetButton =
        document.getElementById("reset-filters");

    machineFilter.addEventListener(
        "change",
        renderAnomalyTable
    );

    methodFilter.addEventListener(
        "change",
        renderAnomalyTable
    );

    resetButton.addEventListener(
        "click",
        function () {

            machineFilter.value = "all";

            methodFilter.value = "all";

            renderAnomalyTable();

        }
    );

}

async function loadCSV(filePath) {

    const response = await fetch(filePath);

    if (!response.ok) {

        throw new Error(
            `HTTP error: ${response.status}`
        );

    }

    const csvText = await response.text();

    const parsedData = Papa.parse(csvText, {

        header: true,

        dynamicTyping: true,

        skipEmptyLines: "greedy"

    });

    if (parsedData.errors.length > 0) {

        throw new Error(
            `Invalid CSV file: ${filePath}`
        );

    }

    return parsedData.data;

}


function renderContaminationChart(records) {

    const contamination = [];
    const anomalies = [];

    for (const record of records) {

        contamination.push(
            record["Contamination (%)"]
        );

        anomalies.push(
            record["Anomalies"]
        );

    }

    const trace = {

        x: contamination,

        y: anomalies,

        type: "scatter",

        mode: "lines+markers",

        line: {
            color: "#4278b9",
            width: 3
        },

        marker: {
            size: 9
        }

    };

    const layout = createChartLayout(
        "Contamination (%)",
        "Detected Anomalies"
    );

    Plotly.newPlot(
        "contamination-chart",
        [trace],
        layout,
        CHART_CONFIG
    );

}



function renderAblationChart(records) {

    const models = [];
    const detected = [];

    for (const record of records) {

        models.push(record["Model"]);

        detected.push(
            record["High Temperature Detected"]
        );

    }

    const trace = {

        x: models,

        y: detected,

        type: "bar",

        marker: {
            color: "#4278b9"
        },

        text: detected,

        textposition: "auto"

    };

    const layout = createChartLayout(
        "",
        "Temperature Cases Detected"
    );

    layout.yaxis.dtick = 1;

    layout.xaxis.tickangle = -20;

    layout.margin.b = 100;

    Plotly.newPlot(
        "ablation-chart",
        [trace],
        layout,
        CHART_CONFIG
    );

}



function renderIQRChart(records) {

    const multipliers = [];
    const mlAnomalies = [];
    const iqrAnomalies = [];
    const hybridAnomalies = [];

    for (const record of records) {

        multipliers.push(
            record["Multiplier"] + " × IQR"
        );

        mlAnomalies.push(
            record["ML Anomalies"]
        );

        iqrAnomalies.push(
            record["IQR Anomalies"]
        );

        hybridAnomalies.push(
            record["Hybrid Anomalies"]
        );

    }

    const traces = [

        {
            x: multipliers,
            y: mlAnomalies,
            type: "bar",
            name: "Isolation Forest",
            marker: {color: "#4278b9"}
        },

        {
            x: multipliers,
            y: iqrAnomalies,
            type: "bar",
            name: "Temperature IQR",
            marker: {color: "#d99b36"}
        },

        {
            x: multipliers,
            y: hybridAnomalies,
            type: "bar",
            name: "Hybrid Detection",
            marker: {color: "#299b76"}
        }

    ];

    const layout = createChartLayout(
        "IQR Multiplier",
        "Detected Anomalies"
    );

    layout.barmode = "group";

    layout.legend = {
        orientation: "h",
        y: 1.15
    };

    layout.margin.t = 60;

    Plotly.newPlot(
        "iqr-chart",
        traces,
        layout,
        CHART_CONFIG
    );

}


function renderTestingChart() {

    const trace = {

        x: [
            23,
            15,
            23,
            14
        ],

        y: [
            "Data Processing",
            "Manufacturing Analytics",
            "Hybrid Anomaly Detection",
            "System Integration"
        ],

        type: "bar",

        orientation: "h",

        marker: {
            color: "#299b76"
        },

        text: [
            "23/23",
            "15/15",
            "23/23",
            "14/14"
        ],

        textposition: "auto"

    };

    const layout = createChartLayout(
        "Passed Tests"
    );

    layout.margin.l = 190;

    layout.yaxis.autorange = "reversed";

    Plotly.newPlot(
        "testing-chart",
        [trace],
        layout,
        CHART_CONFIG
    );

}


async function loadMethodology() {

    try {

        const contaminationRecords = await loadCSV(
            "data/local/contamination_experiments.csv"
        );

        const ablationRecords = await loadCSV(
            "data/local/feature_ablation_experiments.csv"
        );

        const iqrRecords = await loadCSV(
            "data/local/iqr_experiments.csv"
        );

        renderContaminationChart(
            contaminationRecords
        );

        renderAblationChart(
            ablationRecords
        );

        renderIQRChart(
            iqrRecords
        );

        setText(
            "experiment-status",
            "Experimental results loaded successfully."
        );

    } catch (error) {

        console.error(error);

        setText(
            "experiment-status",
            "Unable to load experimental results."
        );

    }

    renderTestingChart();

}


async function loadDashboard() {

    try {

        const response = await fetch(
            "data/local/results.json"
        );

        if (!response.ok) {

            throw new Error(
                `HTTP error: ${response.status}`
            );

        }

        const data = await response.json();

        renderOverview(data);

        renderProductionChart(data);

        renderStatusChart(data);

        renderValidationChart(data);

        renderAIInsights(data);

        setText(
            "system-status",
            "Manufacturing data loaded successfully."
        );

    } catch (error) {

        console.error(error);

        setText(
            "system-status",
            "Unable to load manufacturing data."
        );

    }

}

const CHART_CONFIG = {
    responsive: true,
    displaylogo: false
};


function createChartLayout(xTitle = "", yTitle = "") {

    return {
        autosize: true,
        height: 340,

        margin: {
            t: 20,
            b: 65,
            l: 60,
            r: 20
        },

        paper_bgcolor: "transparent",
        plot_bgcolor: "transparent",

        font: {
            family: "Arial, sans-serif",
            color: "#142338",
            size: 12
        },

        xaxis: {
            title: xTitle,
            automargin: true
        },

        yaxis: {
            title: yTitle,
            rangemode: "tozero",
            gridcolor: "#e2e8f0",
            automargin: true
        }
    };

}

function renderProductionChart(data) {

    const metrics = data.metrics;

    const production =
        metrics.production_count_by_machine;

    const operational =
        metrics.operational_production_by_machine;

    const machines = Object.keys(production);

    const totalValues = [];

    const operationalValues = [];

    for (const machine of machines) {

        totalValues.push(production[machine]);

        operationalValues.push(
            operational[machine] ?? 0
        );

    }

    const traces = [

        {
            x: machines,
            y: totalValues,
            type: "bar",
            name: "Valid Records",
            marker: {
                color: "#4278b9"
            }
        },

        {
            x: machines,
            y: operationalValues,
            type: "bar",
            name: "Operational Records",
            marker: {
                color: "#299b76"
            }
        }

    ];

    const layout = createChartLayout(
        "Machine",
        "Records"
    );

    layout.barmode = "group";

    layout.legend = {
        orientation: "h",
        y: 1.15
    };

    layout.margin.t = 55;

    Plotly.newPlot(
        "production-chart",
        traces,
        layout,
        CHART_CONFIG
    );

}

function renderStatusChart(data) {

    const distribution =
        data.metrics.production_status_distribution;

    const trace = {
        labels: Object.keys(distribution),

        values: Object.values(distribution),

        type: "pie",

        hole: 0.55,

        sort: false,

        marker: {
            colors: [
                "#299b76",
                "#d95c53",
                "#d99b36"
            ]
        },

        textinfo: "percent",

        hoverinfo: "label+value+percent"
    };

    const layout = createChartLayout();

    layout.legend = {
        orientation: "h",
        y: -0.1
    };

    Plotly.newPlot(
        "status-chart",
        [trace],
        layout,
        CHART_CONFIG
    );

}

function renderValidationChart(data) {

    const summary = data.validation_summary;

    const labels = {

        invalid_timestamp: "Invalid Timestamp",

        invalid_machine_id: "Invalid Machine ID",

        invalid_product_id: "Invalid Product ID",

        invalid_cycle_time: "Invalid Cycle Time",

        invalid_production_status: "Invalid Status",

        invalid_defect_count: "Invalid Defect Count",

        invalid_temperature: "Invalid Temperature",

        duplicate_record: "Duplicate Record"

    };

    const categories = [];

    const values = [];

    for (const rule of Object.keys(summary)) {

        categories.push(labels[rule] ?? rule);

        values.push(summary[rule]);

    }

    const trace = {
        x: values,
        y: categories,
        type: "bar",
        orientation: "h",

        marker: {
            color: "#c18425"
        },

        text: values,

        textposition: "auto"
    };

    const layout = createChartLayout(
        "Affected Records"
    );

    layout.margin.l = 170;

    layout.yaxis.autorange = "reversed";

    layout.xaxis.dtick = 1;

    Plotly.newPlot(
        "validation-chart",
        [trace],
        layout,
        CHART_CONFIG
    );

}

function renderAIInsights(data) {

    const anomaly = data.anomaly_detection;

    if (anomaly.status !== "completed") {

        setText("ml-anomalies", "N/A");

        setText("temperature-outliers", "N/A");

        setText("anomaly-rate", "N/A");

        setText(
            "ai-status",
            anomaly.reason ?? "Analysis unavailable."
        );

        setText(
            "anomaly-machine-chart",
            "Anomaly analysis unavailable."
        );

        setText(
            "detection-method-chart",
            "Anomaly analysis unavailable."
        );

        return;

    }

    setText(
        "ai-status",
        "Hybrid anomaly detection completed."
    );

    setText(
        "ml-anomalies",
        formatNumber(anomaly.ml_anomalies)
    );

    setText(
        "temperature-outliers",
        formatNumber(anomaly.temperature_outliers)
    );

    setText(
        "anomaly-rate",
        formatNumber(
            anomaly.hybrid_anomaly_rate,
            2
        ) + "%"
    );

    const machines = Object.keys(
        data.metrics.operational_production_by_machine
    );

    const counts = [];

    for (const machine of machines) {

        counts.push(
            anomaly.anomalies_by_machine[machine] ?? 0
        );

    }

    const machineTrace = {

        x: machines,

        y: counts,

        type: "bar",

        marker: {
            color: "#c18425"
        },

        text: counts,

        textposition: "auto"

    };

    const machineLayout = createChartLayout(
        "Machine",
        "Anomalies"
    );

    machineLayout.yaxis.dtick = 1;

    Plotly.newPlot(
        "anomaly-machine-chart",
        [machineTrace],
        machineLayout,
        CHART_CONFIG
    );

    const methodTrace = {

        labels: [
            "Isolation Forest Only",
            "Temperature IQR Only",
            "Both Methods"
        ],

        values: [
            anomaly.ml_only,
            anomaly.iqr_only,
            anomaly.detected_by_both
        ],

        type: "pie",

        hole: 0.55,

        sort: false,

        marker: {
            colors: [
                "#4278b9",
                "#d99b36",
                "#8b75bb"
            ]
        },

        textinfo: "value+percent"

    };

    const methodLayout = createChartLayout();

    methodLayout.legend = {
        orientation: "h",
        y: -0.1
    };

    if (anomaly.hybrid_anomalies === 0) {

        setText(
            "detection-method-chart",
            "No anomalies detected."
        );

    } else {

        Plotly.newPlot(
            "detection-method-chart",
            [methodTrace],
            methodLayout,
            CHART_CONFIG
        );

    }

}

initializeAnomalyFilters();

loadDashboard();

loadAnomalyReport();

loadMethodology();
