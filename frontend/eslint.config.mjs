import { vueTsConfigs, withVueTs } from '@vue/eslint-config-typescript'
import pluginVue from 'eslint-plugin-vue'

// The official Vue style guide rules (incl. attribute order) plus typescript-eslint's recommended.
export default withVueTs(
  { ignores: ['dist', 'src/api/schema.d.ts'] },
  pluginVue.configs['flat/recommended'],
  vueTsConfigs.recommended,
)
