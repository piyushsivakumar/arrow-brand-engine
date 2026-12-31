/**
 * Uploads job photos from a Drive folder to the Google Business Profile.
 * NEEDS Google's Business Profile API access (apply once the profile has been verified 60+ days).
 * Script properties: PHOTO_FOLDER_ID (folder of approved photos), LOCATION = "accounts/<id>/locations/<id>".
 * Put only photos with no faces, addresses or client details in the folder.
 * appsscript.json needs the scopes .../auth/business.manage, .../auth/drive and .../auth/script.external_request.
 */
function uploadPhotos() {
  var props = PropertiesService.getScriptProperties();
  var folder = DriveApp.getFolderById(props.getProperty('PHOTO_FOLDER_ID'));
  var location = props.getProperty('LOCATION');
  var files = folder.getFiles(), n = 0;
  while (files.hasNext() && n < 2) {
    var f = files.next();
    if (f.getDescription() === 'uploaded' || f.getMimeType().indexOf('image/') !== 0) continue;
    var auth = { Authorization: 'Bearer ' + ScriptApp.getOAuthToken() };
    var call = function (url, options) {
      var res = UrlFetchApp.fetch(url, options);
      return JSON.parse(res.getContentText() || '{}');
    };
    var base = 'https://mybusiness.googleapis.com/v4/' + location + '/media';
    var ref = call(base + ':startUpload', { method: 'post', headers: auth });
    UrlFetchApp.fetch('https://mybusiness.googleapis.com/upload/v1/media/' + ref.resourceName + '?upload_type=media',
      { method: 'post', headers: auth, contentType: f.getMimeType(), payload: f.getBlob().getBytes() });
    call(base, { method: 'post', headers: auth, contentType: 'application/json',
      payload: JSON.stringify({ mediaFormat: 'PHOTO', locationAssociation: { category: 'AT_WORK' }, dataRef: ref }) });
    f.setDescription('uploaded');
    n++;
  }
}
