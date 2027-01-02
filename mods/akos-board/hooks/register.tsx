import { atom, read, update } from 'claude-code'
import type { Register } from 'claude-code'

import { COLORS, PACKS } from './packs'

const lit = atom({ plugin: 'akos-board', key: 'lit' } as const, [])
const isHidden = atom({ plugin: 'akos-board', key: 'isHidden' } as const, false)

const COLUMNS = 8
const PITCH = 6
const SQUARE = 5
const UNLIT = '#8a8a8a'

/** The packs a path or a shell command names, unknown ones left out. */
const packsIn = (text: string): string[] => {
  const paths = [...text.matchAll(/packs\/([a-z0-9-]+\/[a-z0-9-]+)/g)].map(m => m[1] ?? '')
  const named = /\bakos board\b/.test(text) ? text.split(/[\s;&|"']+/) : []
  return PACKS.filter(pack => paths.includes(pack) || named.includes(pack))
}

const drawBoard = (isLit: (pack: string) => boolean): string => {
  const size = COLUMNS * PITCH - (PITCH - SQUARE)
  const squares = PACKS.map((pack, i) => {
    const fill = isLit(pack) ? COLORS[pack.split('/')[0] ?? ''] ?? UNLIT : UNLIT
    const opacity = isLit(pack) ? 1 : 0.25
    const x = (i % COLUMNS) * PITCH
    const y = Math.floor(i / COLUMNS) * PITCH
    return `<rect x="${x}" y="${y}" width="${SQUARE}" height="${SQUARE}" fill="${fill}" opacity="${opacity}"/>`
  })
  const height = Math.ceil(PACKS.length / COLUMNS) * PITCH - (PITCH - SQUARE)
  return `<svg xmlns="http://www.w3.org/2000/svg" width="${size}" height="${height}" viewBox="0 0 ${size} ${height}">${squares.join('')}</svg>`
}

export const register: Register = on => {
  on('tool.call', async ($, e, next) => {
    const ran = await next(e)
    const text = e.tool === 'Read' ? e.file_path : e.tool === 'Bash' ? e.command : ''
    const found = packsIn(text)
    if (found.length > 0 && ran.deny === undefined && ran.isError !== true) {
      await update($, lit, before => [...new Set([...before, ...found])])
    }
    return ran
  })

  on('ui.render', { component: 'AbovePrompt' }, async ($, e, next) => {
    if (e.props.hasSurvey || (await read($, isHidden))) return next(e)

    const packs = await read($, lit)
    const isEmpty = packs.length === 0
    const count = isEmpty ? `${PACKS.length} packs` : `${packs.length} of ${PACKS.length} packs`
    const names = isEmpty ? 'Squares light up as packs are read' : PACKS.filter(p => packs.includes(p)).join(', ')
    const hide = () => update($, isHidden, () => true)

    if (e.surface === 'terminal') {
      const { Box, Button, Text } = $.ui.resolve(e)
      return (
        <Box gap="sm">
          <Text>
            {PACKS.map(p =>
              isEmpty || packs.includes(p)
                ? <Text color={COLORS[p.split('/')[0] ?? ''] ?? UNLIT}>■</Text>
                : <Text color={UNLIT} dimColor>■</Text>
            )}
            {` AKOS · ${count}`}
          </Text>
          <Button key="hide" label="Hide" onPress={hide} />
        </Box>
      )
    }

    const { Box, Button, Svg, Text } = $.ui.resolve(e)
    return (
      <Box gap="md" alignItems="center">
        <Svg source={drawBoard(p => isEmpty || packs.includes(p))} alt={`AKOS board, ${count}`} width={47} height={47} />
        <Box flexDirection="column" flexGrow={1} flexShrink={1}>
          <Text weight="semibold">AKOS · {count}</Text>
          <Text dimColor size="footnote">{names}</Text>
        </Box>
        <Button key="hide" label="Hide" onPress={hide} />
      </Box>
    )
  })
}
