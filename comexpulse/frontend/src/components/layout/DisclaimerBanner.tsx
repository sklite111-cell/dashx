export default function DisclaimerBanner() {
  return (
    <div className="bg-amber-900/30 border-b border-amber-700/50 px-4 py-2 text-center">
      <p className="text-xs text-amber-200">
        <strong>Simulated data — for demonstration purposes only.</strong> This dashboard displays entirely synthetic, randomly generated data and does not reflect real COMEX prices, open interest, or options flow. Not for trading decisions.
      </p>
    </div>
  );
}
