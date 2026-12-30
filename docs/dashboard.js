
// Dashboard configuration

const CHART_CONFIG = {
    responsive: true,
    displaylogo: false
};


// 1. Utility functions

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


function formatPercentage(value) {

    if (value === null || value === undefined) {
        return "N/A";
    }

    return formatNumber(value, 2) + "%";
}


function createTableCell(row, value) {

    const cell = document.createElement("td");

    cell.textContent = value ?? "N/A";

    row.appendChild(cell);
}


// 2. Manufacturing overview

function renderOverview(data) {

    const metrics = data.metrics;

    setText(
        "total-records",
        formatNumber(metrics.total_records)
    );

    setText(
        "valid-records",
        formatNumber(metrics.valid_records)
    );

    setText(
        "invalid-records",
        formatNumber(metrics.invalid_records)
    );

    setText(
        "error-rate",
        formatPercentage(metrics.error_rate)
    );

    setText(
        "average-cycle-time",
        formatNumber(metrics.average_cycle_time, 2)
    );

    setText(
        "operational-cycle-time",
        formatNumber(
            metrics.average_operational_cycle_time, 2
        )
    );

    setText(
        "total-defects",
        formatNumber(metrics.total_defects)
    );

    setText(
        "machine-count",
        Object.keys(
            metrics.production_count_by_machine
        ).length
    );
}


// 3. Chart configuration

function createChartLayout(xTitle, yTitle) {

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


// 4. Production analytics

function renderProductionChart(data) {

    const production =
        data.metrics.production_count_by_machine;

    const machines = Object.keys(production);

    const counts = Object.values(production);

    const trace = {

        x: machines,

        y: counts,

        type: "bar",

        marker: {
            color: "#4278b9"
        },

        text: counts,

        textposition: "auto"
    };

    const layout = createChartLayout(
        "Machine",
        "Valid Records"
    );

    return Plotly.newPlot(
        "production-chart",
        [trace],
        layout,
        CHART_CONFIG
    );
}


function renderProductionStatus(data) {

    const distribution =
        data.metrics.production_status_distribution;

    setText(
        "completed-records",
        formatNumber(distribution.Completed)
    );

    setText(
        "rejected-records",
        formatNumber(distribution.Rejected)
    );

    setText(
        "downtime-records",
        formatNumber(distribution.Downtime)
    );
}


// 5. Data validation summary

function renderValidationSummary(data) {

    const summary = data.validation_summary;

    const labels = {

        invalid_timestamp: "Invalid Timestamp",

        invalid_machine_id: "Invalid Machine ID",

        invalid_product_id: "Invalid Product ID",

        invalid_cycle_time: "Invalid Cycle Time",

        invalid_production_status: "Invalid Production Status",

        invalid_defect_count: "Invalid Defect Count",

        invalid_temperature: "Invalid Temperature",

        duplicate_record: "Duplicate Record"
    };

    const tableBody = document.getElementById(
        "validation-table-body"
    );

    tableBody.replaceChildren();

    for (const rule of Object.keys(summary)) {

        const row = document.createElement("tr");

        createTableCell(row, labels[rule] ?? rule);

        createTableCell(row, summary[rule]);

        tableBody.appendChild(row);
    }
}


// 6. Anomaly detection

async function renderAnomalyDetection(data) {

    const anomaly = data.anomaly_detection;

    setText(
        "analyzed-records",
        formatNumber(anomaly.analyzed_records)
    );

    if (anomaly.status !== "completed") {

        setText("normal-records", "N/A");

        setText("anomaly-count", "N/A");

        setText("anomaly-rate", "N/A");

        setText(
            "ai-status",
            anomaly.reason ?? "Anomaly detection unavailable."
        );

        setText(
            "anomaly-machine-chart",
            "Anomaly analysis unavailable."
        );

        setText("model-neighbors", "N/A");

        setText("model-contamination", "N/A");

        return;
    }

    setText(
        "ai-status",
        "Local Outlier Factor analysis completed."
    );

    setText(
        "normal-records",
        formatNumber(anomaly.normal_records)
    );

    setText(
        "anomaly-count",
        formatNumber(anomaly.anomaly_count)
    );

    setText(
        "anomaly-rate",
        formatPercentage(anomaly.anomaly_rate)
    );

    renderModelConfiguration(anomaly.model_configuration);

    await renderAnomalyChart(data);
}


function renderAnomalyChart(data) {

    const anomaly = data.anomaly_detection;

    const machines = Object.keys(
        data.metrics.operational_production_by_machine
    );

    const counts = [];

    for (const machine of machines) {

        counts.push(
            anomaly.anomalies_by_machine[machine] ?? 0
        );
    }

    const trace = {

        x: machines,

        y: counts,

        type: "bar",

        marker: {
            color: "#c18425"
        },

        text: counts,

        textposition: "auto"
    };

    const layout = createChartLayout(
        "Machine",
        "Detected Anomalies"
    );

    layout.yaxis.dtick = 1;

    return Plotly.newPlot(
        "anomaly-machine-chart",
        [trace],
        layout,
        CHART_CONFIG
    );
}


// 7. Model configuration

function renderModelConfiguration(configuration) {

    setText(
        "model-neighbors",
        configuration.n_neighbors
    );

    setText(
        "model-contamination",
        formatPercentage(
            configuration.contamination * 100
        )
    );
}


// 8. Anomaly report

function renderAnomalyTable(records) {

    const tableBody = document.getElementById(
        "anomaly-table-body"
    );

    tableBody.replaceChildren();

    for (const record of records) {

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

        createTableCell(
            row,
            formatNumber(record["Temperature"], 2)
        );

        createTableCell(
            row,
            formatNumber(record["Anomaly Score"], 6)
        );

        tableBody.appendChild(row);
    }

    setText(
        "anomaly-table-status",
        `Showing ${records.length} detected anomalies.`
    );
}


async function loadAnomalyReport(anomaly) {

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

            throw new Error("Invalid anomaly report CSV.");
        }

        if (parsedData.data.length !== anomaly.anomaly_count) {

            throw new Error(
                "Anomaly report does not match the JSON summary."
            );
        }

        renderAnomalyTable(parsedData.data);

        if (anomaly.status !== "completed") {

            setText(
                "anomaly-table-status",
                "Anomaly detection was not performed."
            );
        }

    } catch (error) {

        console.error(error);

        setText(
            "anomaly-table-status",
            "Unable to load anomaly report."
        );
    }
}


// 9. Dashboard initialization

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

        renderProductionStatus(data);

        renderValidationSummary(data);

        await renderProductionChart(data);

        await renderAnomalyDetection(data);

        await loadAnomalyReport(data.anomaly_detection);

        setText(
            "system-status",
            "Manufacturing summary loaded successfully."
        );

    } catch (error) {

        console.error(error);

        setText(
            "system-status",
            "Unable to load manufacturing data."
        );

        setText(
            "anomaly-table-status",
            "Anomaly report unavailable."
        );
    }
}


loadDashboard();
