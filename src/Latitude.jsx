import React, { useState } from "react";
import "./Latitude.css";

function Latitude() {
  const [latitude, setLatitude] = useState("");
  const [longitude, setLongitude] = useState("");
  const [error, setError] = useState("");
  const [details, setDetails] = useState(null);
  const [loading, setLoading] = useState(false);
  const [showDetails, setShowDetails] = useState(false);
  const [file, setFile] = useState(null);

  const handleLatitudeChange = (event) => {
    const value = event.target.value;
    if (/^-?\d*\.?\d*$/.test(value) || value === "") {
      setLatitude(value);
      setError("");
    } else {
      setError("Please enter a valid latitude.");
    }
  };

  const handleLongitudeChange = (event) => {
    const value = event.target.value;
    if (/^-?\d*\.?\d*$/.test(value) || value === "") {
      setLongitude(value);
      setError("");
    } else {
      setError("Please enter a valid longitude.");
    }
  };

  const handleFileChange = (event) => {
    setFile(event.target.files[0]);
  };

  const handleSubmit = async (event) => {
    event.preventDefault();
    if (!latitude || !longitude) {
      setError("Latitude and Longitude are required.");
      return;
    }
    setLoading(true);
    try {
      const response = await fetch(
        `http://127.0.0.1:5000/api/search?lat=${latitude}&lng=${longitude}`
      );
      if (!response.ok) {
        throw new Error("No company found for these coordinates");
      }
      const data = await response.json();
      setDetails([data]);
      setShowDetails(true);
      setError("");
    } catch (err) {
      setError(err.message);
      setDetails(null);
      setShowDetails(false);
    } finally {
      setLoading(false);
    }
  };


  const handleFileUpload = async () => {
    if (!file) {
      setError("Please choose a file before uploading.");
      return;
    }
    setLoading(true);
    try {
      const formData = new FormData();
      formData.append("file", file);

      const response = await fetch("http://127.0.0.1:5000/api/upload", {
        method: "POST",
        body: formData,
      });

      if (!response.ok) {
        throw new Error("Failed to process file");
      }

      const data = await response.json();
      setDetails(data);
      setShowDetails(true);
      setError("");
    } catch (err) {
      setError(err.message);
      setDetails(null);
      setShowDetails(false);
    } finally {
      setLoading(false);
    }
  };

  const handleDownload = async () => {
    try {
      const response = await fetch("http://127.0.0.1:5000/download");
      const blob = await response.blob();
      const url = window.URL.createObjectURL(blob);

      const a = document.createElement("a");
      a.href = url;
      a.download = "company_results.csv";
      document.body.appendChild(a);
      a.click();
      a.remove();
      window.URL.revokeObjectURL(url);
    } catch (err) {
      console.error("Download failed:", err);
    }
  };

  return (
    <div className="Geo">
      <form onSubmit={handleSubmit}>
        <div className="Geo-header">
          <label>
            Latitude:
            <input
              type="text"
              value={latitude}
              onChange={handleLatitudeChange}
              placeholder="Enter Latitude"
            />
          </label>
          <label>
            Longitude:
            <input
              type="text"
              value={longitude}
              onChange={handleLongitudeChange}
              placeholder="Enter Longitude"
            />
          </label>
          <button type="submit" disabled={loading}>
            {loading ? "Loading..." : "Get Details"}
          </button>
        
          <h2>or</h2>
          <div class="file-upload">
              <input type="file" accept=".csv,.xlsx" onChange={handleFileChange} />
              <button
                type="button"
                onClick={handleFileUpload}
                disabled={loading || !file}
              >
                {loading ? "Uploading..." : "Upload File"}
              </button>
          </div>
          
        </div>
      </form>

      {error && <p style={{ color: "red" }}>{error}</p>}

      {showDetails && details && (
        <div className="company-details">
          <h2>Company Details</h2>
          <table
            border="1"
            cellPadding="10"
            style={{ borderCollapse: "collapse", width: "100%" }}
          >
            <thead>
              <tr>
                <th>Company Name</th>
                <th>Address</th>
                <th>Manager</th>
                <th>Role</th>
                <th>Phone</th>
                <th>Email</th>
                <th>Google Maps</th>
              </tr>
            </thead>
            <tbody>
              {details.map((row, index) => (
                <tr key={index}>
                  <td>{row.Company}</td>
                  <td>{row.Address}</td>
                  <td>{row.ManagerName}</td>
                  <td>{row.ManagerRole}</td>
                  <td>{row.ManagerPhone}</td>
                  <td>{row.ManagerEmail}</td>
                  <td>
                    <a href={row.maps_link} target="_blank" rel="noreferrer">
                      View
                    </a>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
          <button className="download-button" onClick={handleDownload}>
            Download CSV
          </button>
        </div>
      )}
    </div>
  );
}

export default Latitude;
