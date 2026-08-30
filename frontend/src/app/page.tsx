import LeftSidebar from '../components/LeftSidebar';
import NotebookCanvas from '../components/NotebookCanvas';
import RightCopilot from '../components/RightCopilot';

export default function Home() {
  return (
    <main className="flex h-screen overflow-hidden bg-white">
      <LeftSidebar />
      <NotebookCanvas />
      <RightCopilot />
    </main>
  );
}
