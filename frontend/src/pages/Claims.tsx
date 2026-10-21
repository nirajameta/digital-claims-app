import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { listClaims, type Claim } from "../api/client";

export default function Claims() {
  const [claims, setClaims] = useState<Claim[]>([]);
  const [error, setError] = useState("");

  useEffect(() => {
    listClaims()
      .then(setClaims)
      .catch(() => setError("Could not load claims."));
  }, []);

  return (
    <section>
      <header className="page-header">
        <div>
          <p className="eyebrow">History</p>
          <h1>My claims</h1>
        </div>
        <Link to="/claims/new" className="button-link">
          New claim
        </Link>
      </header>
      {error ? <p className="alert">{error}</p> : null}
      <div className="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Reference</th>
              <th>Policy</th>
              <th>Type</th>
              <th>Amount</th>
              <th>Status</th>
              <th>Documents</th>
            </tr>
          </thead>
          <tbody>
            {claims.length === 0 ? (
              <tr>
                <td colSpan={6}>No claims submitted yet.</td>
              </tr>
            ) : (
              claims.map((claim) => (
                <tr key={claim.id}>
                  <td>{claim.reference_number}</td>
                  <td>{claim.policy_number}</td>
                  <td>{claim.claim_type}</td>
                  <td>{claim.estimated_amount}</td>
                  <td>
                    <span className="status">{claim.status}</span>
                  </td>
                  <td>{claim.documents.length}</td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>
    </section>
  );
}
