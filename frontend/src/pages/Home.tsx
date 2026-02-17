import React from "react";
import { ChartBlock } from "../components/runtime/ChartBlock";

const Home: React.FC = () => {
  return (
    <div id="4PQ0YBEXW3dUAYhx" style={{"width": "auto", "height": "auto", "padding": "0", "margin": "0", "position": "static", "textAlign": "left", "zIndex": 0, "backgroundColor": "#882e2e", "--chart-color-palette": "default"}}>
    <ChartBlock id="i9fn" styles={{"width": "100%", "minHeight": "400px", "--chart-color-palette": "default"}} chartType="bar-chart" title="Bar Chart Title" color="#3498db" chart={{"barWidth": 30, "orientation": "vertical", "showGrid": true, "showLegend": true, "showTooltip": true, "stacked": false, "animate": true, "legendPosition": "top", "gridColor": "#e0e0e0", "barGap": 4}} series={[{"name": "Series_1", "label": "Series 1", "color": "#3498db"}]} />
    <ChartBlock id="im69" styles={{"width": "100%", "minHeight": "400px", "--chart-color-palette": "default"}} chartType="bar-chart" title="Bar Chart Title" color="#3498db" chart={{"barWidth": 30, "orientation": "vertical", "showGrid": true, "showLegend": true, "showTooltip": true, "stacked": false, "animate": true, "legendPosition": "top", "gridColor": "#e0e0e0", "barGap": 4}} series={[{"name": "Series_1", "label": "Series 1", "color": "#3498db"}]} />
    <ChartBlock id="ibe9" styles={{"width": "100%", "minHeight": "400px", "--chart-color-palette": "default"}} chartType="line-chart" title="Line Chart Title" color="#4CAF50" chart={{"lineWidth": 2, "curveType": "monotone", "showGrid": true, "showLegend": true, "showTooltip": true, "animate": true, "legendPosition": "top", "gridColor": "#e0e0e0", "dotSize": 5}} series={[{"name": "Series_1", "label": "Series 1", "color": "#4CAF50"}]} />    </div>
  );
};

export default Home;
