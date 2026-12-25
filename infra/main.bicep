// ADW_Project sanitized IaC baseline (secrets/IDs omitted)
param location string = 'francecentral'
resource storage 'Microsoft.Storage/storageAccounts@2023-05-01' = { name: 'adwproject', location: location, sku: { name: 'Standard_LRS' }, kind: 'StorageV2', properties: { isHnsEnabled: true, accessTier: 'Hot', supportsHttpsTrafficOnly: true, minimumTlsVersion: 'TLS1_2', allowBlobPublicAccess: false } }
resource bronze 'Microsoft.Storage/storageAccounts/blobServices/containers@2023-05-01' = { name: '${storage.name}/default/bronze', properties: { publicAccess: 'None' } }
resource silver 'Microsoft.Storage/storageAccounts/blobServices/containers@2023-05-01' = { name: '${storage.name}/default/silver', properties: { publicAccess: 'None' } }
resource keyVault 'Microsoft.KeyVault/vaults@2023-07-01' = { name: 'ADW-Project-Key-Vault', location: location, properties: { sku: { family: 'A', name: 'standard' }, tenantId: subscription().tenantId, enableSoftDelete: true, softDeleteRetentionInDays: 90, enablePurgeProtection: false, accessPolicies: [] } }
resource dataFactory 'Microsoft.DataFactory/factories@2018-06-01' = { name: 'ADW-Project-Data-Factory', location: location, identity: { type: 'SystemAssigned' }, properties: {} }
resource accessConnector 'Microsoft.Databricks/accessConnectors@2024-05-01' = { name: 'ADW_Databricks_Connector_Project', location: location, identity: { type: 'SystemAssigned' }, properties: {} }
resource databricks 'Microsoft.Databricks/workspaces@2024-05-01' = { name: 'ADW_Project_Databricks', location: location, sku: { name: 'premium' }, properties: {} }
