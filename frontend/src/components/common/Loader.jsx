export default function Loader({ message = 'Loading data...' }) {
  return (
    <div className="flex flex-col items-center justify-center py-12 gap-3" role="status">
      <div className="w-9 h-9 border-4 border-teal-100 border-t-teal-600 rounded-full animate-spin" />
      <p className="text-sm text-slate-600 font-medium">{message}</p>
    </div>
  );
}
