import { once } from 'node:events'
import process from 'node:process'
import { createServer, searchForWorkspaceRoot } from 'vite'

const [host, port, launchHeader, launchId, cacheDir, fd] = process.argv.slice(2)
const server = await createServer({
  cacheDir,
  server: {
    host,
    port: Number(port),
    strictPort: true,
    open: false,
    headers: { [launchHeader]: launchId },
    // Each demo serves its own optimized dependencies from its data directory.
    fs: { allow: [searchForWorkspaceRoot(process.cwd()), cacheDir] },
  },
})

try {
  const listening = once(server.httpServer, 'listening')
  await Promise.all([listening, server.httpServer.listen({ fd: Number(fd) })])
} catch (error) {
  await server.close()
  throw error
}
