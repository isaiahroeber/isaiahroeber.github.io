/**
 * Calls the Fish Mapper Map
 */

function mapSelectedWater(baseUrl, waterLLID, type) {
	if (waterLLID !== '') {
		var fields = waterLLID.split('*');	
		var llid =  fields[1];
		var waterStmLk = type == "L" ? "lake" : "stream";
		
		var h = 725;
		var w = 950;
		var x = (window.screen.width - w) / 2;
		var y = (window.screen.height - h) / 2;
		var arg = 'left='
				+ x
				+ ',top='
				+ y
				+ ',width='
				+ w
				+ ',height='
				+ h
				+ ',scrollbars=yes,resizable=yes,location=no,directories=no,status=no';
		var url = baseUrl + "gis/maps/fishingGuide/?llid="
				+ llid + "&type=" + waterStmLk + "&toggleLayers=%5b%27River%20Mile%20Points%27%5d&";
		
		var oWin = window.open(url, "mapWindow", arg);
		var fFailed = false;
		// Check for failed attempt to open the popup window.
		try {
			oWin.focus();
		} catch (ex) {
			fFailed = true;
		}
		if (oWin == null || typeof (oWin) == "undefined"
				|| fFailed == true) {
			alert("Warning\nA new window was blocked by 'Popup Blocking'\n software on your computer.\n You must disable this software and try your request again.");
		}
	}
}
